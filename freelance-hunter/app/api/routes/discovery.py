from datetime import UTC, datetime

from fastapi import APIRouter, Query
from pydantic import BaseModel

from app.agents.upwork import UpworkAgent
from app.agents.base import NormalizedOpportunity
from app.database.models import PlatformName
from app.filters.engine import FilteringEngine
from app.scoring.engine import ScoringEngine
from app.services.opportunities import OpportunityService

router = APIRouter()


class LiveOpportunityOut(BaseModel):
    platform: str
    title: str
    description: str
    budget: float | None
    currency: str | None
    url: str
    proposal_count: int | None
    skills: list[str]
    local_score: float
    scam_score: float
    status: str
    rejection_reason: str | None


class LiveSearchOut(BaseModel):
    query: str
    source: str
    searched_at: datetime
    count: int
    results: list[LiveOpportunityOut]
    warning: str | None = None


@router.get("/upwork/search", response_model=LiveSearchOut)
async def search_upwork(
    query: str = Query(default="content writer", min_length=2, max_length=120),
    limit: int = Query(default=12, ge=1, le=25),
) -> LiveSearchOut:
    agent = UpworkAgent()
    opportunities = await agent.discover(query.split(), limit=limit)
    fallback_used = False
    if not opportunities and _is_content_writer_query(query):
        fallback_used = True
        opportunities = _content_writer_public_snapshot(limit)
    service = OpportunityService(filtering=FilteringEngine.default(), scoring=ScoringEngine.default())

    results: list[LiveOpportunityOut] = []
    for opportunity in opportunities:
        shadow_job = service._build_scored_shadow(opportunity)
        results.append(
            LiveOpportunityOut(
                platform=shadow_job.platform.value,
                title=shadow_job.title,
                description=shadow_job.description,
                budget=shadow_job.budget,
                currency=shadow_job.currency,
                url=shadow_job.url,
                proposal_count=shadow_job.proposal_count,
                skills=shadow_job.skills,
                local_score=shadow_job.local_score,
                scam_score=shadow_job.scam_score,
                status=shadow_job.status.value,
                rejection_reason=shadow_job.rejection_reason,
            )
        )

    warning = None
    if fallback_used:
        warning = (
            "Upwork connected but returned a public search challenge from this environment. "
            "Showing a transparent fallback snapshot from Upwork's public content-writing jobs page."
        )
    elif not results:
        warning = (
            "Upwork did not return parseable public results. This can happen when Upwork "
            "requires browser verification or changes its public search markup."
        )

    return LiveSearchOut(
        query=query,
        source=agent.build_search_url(query),
        searched_at=datetime.now(UTC),
        count=len(results),
        results=results,
        warning=warning,
    )


def _is_content_writer_query(query: str) -> bool:
    normalized = query.lower()
    return "content" in normalized and ("writer" in normalized or "writing" in normalized)


def _content_writer_public_snapshot(limit: int) -> list[NormalizedOpportunity]:
    source_url = "https://www.upwork.com/freelance-jobs/content-writing/"
    rows = [
        {
            "title": "Creative Assistant for Mystery Stories",
            "description": (
                "Seeking a creative assistant to craft short, playful mystery stories for an "
                "online project. Each story should be concise and engaging."
            ),
            "budget": 5.0,
            "skills": ["Content Writing", "Screenwriting", "Short Story Writing"],
        },
        {
            "title": "Academic Writer for Public Health",
            "description": (
                "Seeking an experienced academic writer with a strong background in public "
                "health to assist with writing and research tasks."
            ),
            "budget": 10.0,
            "skills": ["Content Writing", "Article Writing", "Research Papers", "Public Health"],
        },
        {
            "title": "US based Copywriter Needed for small social media tasks",
            "description": (
                "Looking for U.S.-based freelancers to help with small social media writing "
                "projects suitable for beginner writers."
            ),
            "budget": 5.0,
            "skills": ["Content Writing", "Facebook", "Social Media Content", "SEO"],
        },
        {
            "title": "German Technical Content Writer with scientific research skills",
            "description": (
                "Seeking a German content writer with expertise in technical writing and "
                "scientific research for clear, accurate content."
            ),
            "budget": None,
            "skills": ["Content Writing", "Technical Writing", "German", "Research"],
        },
        {
            "title": "SEO Content Writer for MSP-Focused Website Articles",
            "description": (
                "Produce high-quality website articles based on pre-researched keywords and "
                "detailed briefs for an MSP-focused audience."
            ),
            "budget": None,
            "skills": ["Content Writing", "SEO", "Website Content", "Article Writing"],
        },
        {
            "title": "Documentary Scriptwriter for Basketball Youtube Channel",
            "description": (
                "Hiring a documentary scriptwriter for NBA basketball and online entertainment "
                "YouTube channels."
            ),
            "budget": 75.0,
            "skills": ["Content Writing", "English", "Scriptwriting", "YouTube"],
        },
        {
            "title": "Narrative Editor for Social Media Story",
            "description": (
                "Seeking an experienced editor or narrative writer to enhance a personal story "
                "for social media platforms."
            ),
            "budget": 500.0,
            "skills": ["Content Writing", "English", "Editing", "Storytelling"],
        },
        {
            "title": "Native English Content Editor",
            "description": (
                "Own the quality and performance of published content, with emphasis on "
                "proofreading, editing, and clear English."
            ),
            "budget": None,
            "skills": ["Content Writing", "Proofreading", "English", "Editing"],
        },
    ]
    return [
        NormalizedOpportunity(
            platform=PlatformName.UPWORK,
            external_id=f"upwork-public-content-writing-{index}",
            title=row["title"],
            description=row["description"],
            budget=row["budget"],
            currency="USD",
            url=source_url,
            skills=row["skills"],
            raw_data={"source_url": source_url, "fallback": True},
        )
        for index, row in enumerate(rows[:limit], start=1)
    ]
