from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user, get_session
from app.database.models import User, UserSettings
from app.schemas import SettingsIn, SettingsOut

router = APIRouter()


@router.get("", response_model=SettingsOut)
async def get_settings(
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> UserSettings:
    settings = await session.get(UserSettings, user.id)
    if settings is None:
        settings = UserSettings(user_id=user.id)
        session.add(settings)
        await session.commit()
        await session.refresh(settings)
    return settings


@router.put("", response_model=SettingsOut)
async def update_settings(
    payload: SettingsIn,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> UserSettings:
    settings = await session.get(UserSettings, user.id)
    if settings is None:
        settings = UserSettings(user_id=user.id)
        session.add(settings)
    settings.keywords = [keyword.strip() for keyword in payload.keywords if keyword.strip()]
    settings.min_budget = payload.min_budget
    settings.platforms = [platform.value for platform in payload.platforms]
    settings.telegram_enabled = payload.telegram_enabled
    settings.min_alert_score = payload.min_alert_score
    await session.commit()
    await session.refresh(settings)
    return settings

