from datetime import UTC, datetime, time

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user, get_session
from app.database.models import Alert, Job, PlatformName, User
from app.schemas import MetricsOut

router = APIRouter()


@router.get("/metrics", response_model=MetricsOut)
async def dashboard_metrics(
    _: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> MetricsOut:
    today_start = datetime.combine(datetime.now(UTC).date(), time.min, tzinfo=UTC)
    jobs_found_today = await session.scalar(
        select(func.count()).select_from(Job).where(Job.created_at >= today_start)
    )
    average_score = await session.scalar(select(func.coalesce(func.avg(Job.local_score), 0)))
    alerted_today = await session.scalar(
        select(func.count()).select_from(Alert).where(Alert.sent_at >= today_start)
    )

    platform_breakdown: dict[str, int] = {}
    for platform in PlatformName:
        count = await session.scalar(
            select(func.count()).select_from(Job).where(Job.platform == platform)
        )
        platform_breakdown[platform.value] = int(count or 0)

    return MetricsOut(
        jobs_found_today=int(jobs_found_today or 0),
        average_score=float(average_score or 0),
        platform_breakdown=platform_breakdown,
        alerted_today=int(alerted_today or 0),
    )

