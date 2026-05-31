import json
from dataclasses import dataclass
from typing import Any

import httpx
from redis.asyncio import Redis
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.database.models import Job, JobAnalysis
from app.utils.metrics import AI_ANALYSIS_REQUESTS
from app.utils.sanitize import compact_description


@dataclass(frozen=True)
class AIAnalysisResult:
    summary: str
    opportunity_score: float
    reasoning: str
    proposal_draft: str
    risk_analysis: str
    raw_response: dict[str, Any]
    token_input_estimate: int
    token_output_estimate: int


class AIAnalysisService:
    def __init__(self, redis: Redis | None = None, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.redis = redis

    async def analyze(self, session: AsyncSession, job: Job) -> JobAnalysis | None:
        existing = await session.execute(
            select(JobAnalysis).where(
                (JobAnalysis.content_hash == job.content_hash)
                & (JobAnalysis.model == self.settings.openai_model)
            )
        )
        cached_db = existing.scalar_one_or_none()
        if cached_db:
            return cached_db
        if job.local_score < self.settings.ai_min_local_score:
            return None

        redis_key = f"ai-analysis:{self.settings.openai_model}:{job.content_hash}"
        if self.redis is not None:
            cached = await self.redis.get(redis_key)
            if cached:
                result = AIAnalysisResult(**json.loads(cached))
                analysis = self._to_model(job, result)
                session.add(analysis)
                await session.commit()
                return analysis

        if not self.settings.openai_api_key:
            result = self._deterministic_fallback(job)
        else:
            result = await self._call_openai(job)

        analysis = self._to_model(job, result)
        session.add(analysis)
        await session.commit()
        if self.redis is not None:
            await self.redis.set(redis_key, json.dumps(result.__dict__), ex=60 * 60 * 24 * 365)
        return analysis

    def _to_model(self, job: Job, result: AIAnalysisResult) -> JobAnalysis:
        return JobAnalysis(
            job_id=job.id,
            content_hash=job.content_hash,
            model=self.settings.openai_model,
            summary=result.summary,
            opportunity_score=result.opportunity_score,
            reasoning=result.reasoning,
            proposal_draft=result.proposal_draft,
            risk_analysis=result.risk_analysis,
            token_input_estimate=result.token_input_estimate,
            token_output_estimate=result.token_output_estimate,
            raw_response=result.raw_response,
        )

    async def _call_openai(self, job: Job) -> AIAnalysisResult:
        compact_payload = {
            "platform": job.platform.value,
            "title": job.title,
            "budget": job.budget,
            "currency": job.currency,
            "client_rating": job.client_rating,
            "proposal_count": job.proposal_count,
            "category": job.category,
            "skills": job.skills[:15],
            "description": compact_description(job.description, 1500),
        }
        prompt = (
            "Analyze this freelance opportunity. Return only compact JSON with keys: "
            "summary, opportunity_score, reasoning, proposal_draft, risk_analysis. "
            "Use concise strings and opportunity_score 0-100.\n"
            + json.dumps(compact_payload, separators=(",", ":"), default=str)
        )
        AI_ANALYSIS_REQUESTS.labels(self.settings.openai_model).inc()
        async with httpx.AsyncClient(timeout=self.settings.openai_timeout_seconds) as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {self.settings.openai_api_key}"},
                json={
                    "model": self.settings.openai_model,
                    "messages": [
                        {
                            "role": "system",
                            "content": "You are a concise freelance opportunity analyst.",
                        },
                        {"role": "user", "content": prompt},
                    ],
                    "temperature": 0.2,
                    "max_tokens": 450,
                    "response_format": {"type": "json_object"},
                },
            )
            response.raise_for_status()
            raw = response.json()
        content = raw["choices"][0]["message"]["content"]
        parsed = json.loads(content)
        return AIAnalysisResult(
            summary=str(parsed.get("summary", ""))[:800],
            opportunity_score=float(parsed.get("opportunity_score", job.local_score)),
            reasoning=str(parsed.get("reasoning", ""))[:800],
            proposal_draft=str(parsed.get("proposal_draft", ""))[:2200],
            risk_analysis=str(parsed.get("risk_analysis", ""))[:800],
            raw_response=raw,
            token_input_estimate=len(prompt) // 4,
            token_output_estimate=len(content) // 4,
        )

    def _deterministic_fallback(self, job: Job) -> AIAnalysisResult:
        description = compact_description(job.description, 500)
        proposal = (
            f"Hi, I saw your {job.platform.value} post about {job.title}. "
            "I can help scope the work, confirm priorities, and deliver a reliable first "
            "version quickly. I have experience with the relevant automation, research, "
            "writing, and technical workflows. Could you share the current assets, deadline, "
            "and success criteria?"
        )
        return AIAnalysisResult(
            summary=description,
            opportunity_score=job.local_score,
            reasoning="Local score qualified this opportunity; OpenAI is not configured.",
            proposal_draft=proposal,
            risk_analysis=f"Local scam score: {job.scam_score:.1f}/100.",
            raw_response={"fallback": True},
            token_input_estimate=0,
            token_output_estimate=0,
        )

