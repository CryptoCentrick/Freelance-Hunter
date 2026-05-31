from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.base import NormalizedOpportunity
from app.database.models import Job, JobStatus
from app.filters.engine import FilteringEngine
from app.scoring.engine import ScoringEngine
from app.utils.hashing import opportunity_fingerprint
from app.utils.sanitize import sanitize_text


class OpportunityService:
    def __init__(
        self,
        filtering: FilteringEngine | None = None,
        scoring: ScoringEngine | None = None,
    ) -> None:
        self.filtering = filtering or FilteringEngine.default()
        self.scoring = scoring or ScoringEngine.default()

    def _build_scored_shadow(self, opportunity: NormalizedOpportunity) -> Job:
        content_hash = opportunity_fingerprint(
            opportunity.platform.value,
            opportunity.title,
            opportunity.description,
            opportunity.budget,
            opportunity.client_name,
        )
        job = Job(
            platform=opportunity.platform,
            external_id=opportunity.external_id,
            title=sanitize_text(opportunity.title, 500),
            description=sanitize_text(opportunity.description),
            budget=opportunity.budget,
            currency=opportunity.currency,
            url=opportunity.url,
            client_name=(
                sanitize_text(opportunity.client_name, 300) if opportunity.client_name else None
            ),
            client_rating=opportunity.client_rating,
            posted_at=opportunity.posted_at,
            proposal_count=opportunity.proposal_count,
            category=sanitize_text(opportunity.category, 200) if opportunity.category else None,
            skills=[sanitize_text(skill, 80) for skill in opportunity.skills[:30]],
            location=sanitize_text(opportunity.location, 200) if opportunity.location else None,
            raw_data=opportunity.raw_data,
            content_hash=content_hash,
        )
        decision = self.filtering.evaluate(job)
        score = self.scoring.score(job, decision)
        job.scam_score = decision.scam_score
        job.local_score = score.score
        job.rejection_reason = decision.reason
        job.status = JobStatus.QUALIFIED if decision.accepted else JobStatus.REJECTED
        return job

    async def upsert(self, session: AsyncSession, opportunity: NormalizedOpportunity) -> Job:
        content_hash = opportunity_fingerprint(
            opportunity.platform.value,
            opportunity.title,
            opportunity.description,
            opportunity.budget,
            opportunity.client_name,
        )
        existing = await session.execute(
            select(Job).where(
                (Job.platform == opportunity.platform)
                & (Job.external_id == opportunity.external_id)
            )
        )
        job = existing.scalar_one_or_none()
        if job is not None and job.content_hash == content_hash:
            return job

        if job is None:
            job = Job(
                platform=opportunity.platform,
                external_id=opportunity.external_id,
                title="",
                description="",
                url=opportunity.url,
                content_hash=content_hash,
            )
            session.add(job)

        job.title = sanitize_text(opportunity.title, 500)
        job.description = sanitize_text(opportunity.description)
        job.budget = opportunity.budget
        job.currency = opportunity.currency
        job.url = opportunity.url
        job.client_name = (
            sanitize_text(opportunity.client_name, 300) if opportunity.client_name else None
        )
        job.client_rating = opportunity.client_rating
        job.posted_at = opportunity.posted_at
        job.proposal_count = opportunity.proposal_count
        job.category = sanitize_text(opportunity.category, 200) if opportunity.category else None
        job.skills = [sanitize_text(skill, 80) for skill in opportunity.skills[:30]]
        job.location = sanitize_text(opportunity.location, 200) if opportunity.location else None
        job.raw_data = opportunity.raw_data
        job.content_hash = content_hash

        scored = self._build_scored_shadow(opportunity)
        job.scam_score = scored.scam_score
        job.local_score = scored.local_score
        job.rejection_reason = scored.rejection_reason
        job.status = scored.status
        await session.flush()
        return job
