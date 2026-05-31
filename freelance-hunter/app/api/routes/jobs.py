import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.dependencies import get_current_user, get_session, require_role
from app.core.security import Role
from app.database.models import Job, JobStatus, PlatformName, SavedJob, User
from app.filters.engine import FilterDecision, FilteringEngine
from app.schemas import JobDetailOut, JobOut, OpportunityIn
from app.scoring.engine import ScoringEngine
from app.utils.hashing import opportunity_fingerprint
from app.utils.sanitize import sanitize_text

router = APIRouter()


def _job_query() -> Select[tuple[Job]]:
    return select(Job).options(selectinload(Job.analysis)).order_by(Job.created_at.desc())


@router.get("", response_model=list[JobOut])
async def list_jobs(
    platform: PlatformName | None = None,
    status_filter: JobStatus | None = Query(default=None, alias="status"),
    min_score: float | None = Query(default=None, ge=0, le=100),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    _: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> list[Job]:
    query = _job_query()
    if platform:
        query = query.where(Job.platform == platform)
    if status_filter:
        query = query.where(Job.status == status_filter)
    if min_score is not None:
        query = query.where(Job.local_score >= min_score)
    result = await session.execute(query.limit(limit).offset(offset))
    return list(result.scalars().unique())


@router.get("/{job_id}", response_model=JobDetailOut)
async def get_job(
    job_id: uuid.UUID,
    _: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> Job:
    result = await session.execute(_job_query().where(Job.id == job_id))
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.post("/ingest", response_model=JobOut, status_code=status.HTTP_201_CREATED)
async def ingest_job(
    payload: OpportunityIn,
    _: User = Depends(require_role(Role.ADMIN)),
    session: AsyncSession = Depends(get_session),
) -> Job:
    content_hash = opportunity_fingerprint(
        payload.platform.value,
        payload.title,
        payload.description,
        payload.budget,
        payload.client_name,
    )
    existing = await session.execute(
        select(Job).where(
            (Job.platform == payload.platform) & (Job.external_id == payload.external_id)
        )
    )
    duplicate = existing.scalar_one_or_none()
    if duplicate:
        return duplicate

    job = Job(
        platform=payload.platform,
        external_id=payload.external_id,
        title=sanitize_text(payload.title, 500),
        description=sanitize_text(payload.description),
        budget=payload.budget,
        currency=payload.currency,
        url=str(payload.url),
        client_name=sanitize_text(payload.client_name, 300) if payload.client_name else None,
        client_rating=payload.client_rating,
        posted_at=payload.posted_at,
        proposal_count=payload.proposal_count,
        category=sanitize_text(payload.category, 200) if payload.category else None,
        skills=[sanitize_text(skill, 80) for skill in payload.skills[:30]],
        location=sanitize_text(payload.location, 200) if payload.location else None,
        raw_data=payload.raw_data,
        content_hash=content_hash,
    )

    decision: FilterDecision = FilteringEngine.default().evaluate(job)
    score = ScoringEngine.default().score(job, decision)
    job.scam_score = decision.scam_score
    job.local_score = score.score
    if not decision.accepted:
        job.status = JobStatus.REJECTED
        job.rejection_reason = decision.reason
    else:
        job.status = JobStatus.QUALIFIED

    session.add(job)
    await session.commit()
    await session.refresh(job)
    return job


@router.post("/{job_id}/save", status_code=status.HTTP_204_NO_CONTENT)
async def save_job(
    job_id: uuid.UUID,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> None:
    job = await session.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    existing_count = await session.scalar(
        select(func.count()).select_from(SavedJob).where(
            (SavedJob.user_id == user.id) & (SavedJob.job_id == job_id)
        )
    )
    if not existing_count:
        session.add(SavedJob(user_id=user.id, job_id=job_id, ignored=False))
    job.status = JobStatus.SAVED
    await session.commit()


@router.post("/{job_id}/ignore", status_code=status.HTTP_204_NO_CONTENT)
async def ignore_job(
    job_id: uuid.UUID,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> None:
    job = await session.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    existing = await session.execute(
        select(SavedJob).where((SavedJob.user_id == user.id) & (SavedJob.job_id == job_id))
    )
    saved = existing.scalar_one_or_none()
    if saved:
        saved.ignored = True
    else:
        session.add(SavedJob(user_id=user.id, job_id=job_id, ignored=True))
    job.status = JobStatus.IGNORED
    await session.commit()

