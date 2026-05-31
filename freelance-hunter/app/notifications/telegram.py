from datetime import UTC, datetime

import httpx
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.database.models import Alert, AlertChannel, Job, JobAnalysis, JobStatus, User
from app.utils.metrics import ALERTS_SENT


class TelegramNotifier:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    async def send_job_alert(
        self,
        session: AsyncSession,
        user: User,
        job: Job,
        analysis: JobAnalysis | None,
    ) -> Alert | None:
        if not self.settings.telegram_bot_token or not user.telegram_chat_id:
            return None
        score = analysis.opportunity_score if analysis else job.local_score
        reasoning = analysis.reasoning if analysis else job.rejection_reason or "Qualified locally."
        message = (
            "<b>New Opportunity</b>\n\n"
            f"<b>Platform:</b> {job.platform.value}\n"
            f"<b>Title:</b> {job.title}\n"
            f"<b>Budget:</b> {job.budget or 'Not listed'} {job.currency or ''}\n"
            f"<b>Client Rating:</b> {job.client_rating or 'Unknown'}\n"
            f"<b>Proposal Count:</b> {job.proposal_count if job.proposal_count is not None else 'Unknown'}\n"
            f"<b>AI Score:</b> {score:.1f}\n"
            f"<b>Reasoning:</b> {reasoning[:350]}\n"
            f"<a href=\"{job.url}\">Direct Link</a>"
        )
        payload = {
            "chat_id": user.telegram_chat_id,
            "text": message,
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
            "reply_markup": {
                "inline_keyboard": [
                    [
                        {"text": "View Details", "url": job.url},
                        {"text": "Save", "callback_data": f"save:{job.id}"},
                        {"text": "Ignore", "callback_data": f"ignore:{job.id}"},
                    ]
                ]
            },
        }
        alert = Alert(
            user_id=user.id,
            job_id=job.id,
            channel=AlertChannel.TELEGRAM,
            destination=user.telegram_chat_id,
            payload=payload,
        )
        session.add(alert)
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                response = await client.post(
                    f"https://api.telegram.org/bot{self.settings.telegram_bot_token}/sendMessage",
                    json=payload,
                )
                response.raise_for_status()
            alert.sent_at = datetime.now(UTC)
            job.status = JobStatus.ALERTED
            ALERTS_SENT.labels(AlertChannel.TELEGRAM.value).inc()
        except Exception as exc:  # noqa: BLE001 - alert errors should be persisted, not crash workflow
            alert.error = str(exc)
        await session.flush()
        return alert

