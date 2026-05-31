from redis.asyncio import Redis
from sqlalchemy import select

from app.agents.registry import build_agents
from app.ai.service import AIAnalysisService
from app.core.config import get_settings
from app.core.logging import get_logger
from app.database.models import Job, JobStatus, User, UserSettings
from app.database.session import AsyncSessionLocal
from app.notifications.telegram import TelegramNotifier
from app.services.opportunities import OpportunityService
from app.utils.metrics import SCRAPER_JOBS_DISCOVERED

logger = get_logger(__name__)


async def discovery_job() -> None:
    settings = get_settings()
    redis = Redis.from_url(settings.redis_url, decode_responses=True)
    opportunity_service = OpportunityService()
    ai_service = AIAnalysisService(redis=redis)
    notifier = TelegramNotifier(settings=settings)
    agents = build_agents()

    async with AsyncSessionLocal() as session:
        users_result = await session.execute(select(User).where(User.is_active.is_(True)))
        users = list(users_result.scalars())
        setting_rows = await session.execute(select(UserSettings))
        user_settings = {row.user_id: row for row in setting_rows.scalars()}
        global_keywords = settings.keyword_list

        for agent in agents.values():
            opportunities = await agent.discover(global_keywords, limit=25)
            SCRAPER_JOBS_DISCOVERED.labels(agent.platform.value).inc(len(opportunities))
            for opportunity in opportunities:
                job = await opportunity_service.upsert(session, opportunity)
                if job.status != JobStatus.QUALIFIED:
                    continue
                analysis = await ai_service.analyze(session, job)
                for user in users:
                    prefs = user_settings.get(user.id)
                    if not prefs or not prefs.telegram_enabled or not user.telegram_chat_id:
                        continue
                    if prefs.platforms and job.platform.value not in prefs.platforms:
                        continue
                    min_score = prefs.min_alert_score
                    score = analysis.opportunity_score if analysis else job.local_score
                    if score >= min_score:
                        await notifier.send_job_alert(session, user, job, analysis)
        await session.commit()
    await redis.aclose()
    logger.info("discovery_job_completed")

