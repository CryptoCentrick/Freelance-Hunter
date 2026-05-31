import uuid
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_session, verify_telegram_webhook
from app.database.models import Job, JobStatus, SavedJob, User

router = APIRouter()


@router.post("/webhook", dependencies=[Depends(verify_telegram_webhook)])
async def telegram_webhook(
    payload: dict[str, Any],
    session: AsyncSession = Depends(get_session),
) -> dict[str, bool]:
    callback = payload.get("callback_query")
    if not callback:
        return {"ok": True}

    data = str(callback.get("data", ""))
    message = callback.get("message") or {}
    chat = message.get("chat") or {}
    chat_id = str(chat.get("id", ""))
    if ":" not in data or not chat_id:
        return {"ok": True}

    action, raw_job_id = data.split(":", 1)
    if action not in {"save", "ignore"}:
        return {"ok": True}

    try:
        job_id = uuid.UUID(raw_job_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid job id") from exc

    user_result = await session.execute(select(User).where(User.telegram_chat_id == chat_id))
    user = user_result.scalar_one_or_none()
    job = await session.get(Job, job_id)
    if user is None or job is None:
        return {"ok": True}

    saved_result = await session.execute(
        select(SavedJob).where((SavedJob.user_id == user.id) & (SavedJob.job_id == job.id))
    )
    saved = saved_result.scalar_one_or_none()
    ignored = action == "ignore"
    if saved:
        saved.ignored = ignored
    else:
        session.add(SavedJob(user_id=user.id, job_id=job.id, ignored=ignored))
    job.status = JobStatus.IGNORED if ignored else JobStatus.SAVED
    await session.commit()
    return {"ok": True}
