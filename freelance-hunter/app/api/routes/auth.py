from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import audit, get_session, get_user_by_email, settings_dep
from app.core.config import Settings
from app.core.security import Role, create_access_token, hash_password, verify_password
from app.database.models import User, UserSettings
from app.schemas import LoginIn, TokenOut, UserCreate, UserOut

router = APIRouter()


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register(
    payload: UserCreate,
    request: Request,
    session: AsyncSession = Depends(get_session),
) -> User:
    existing = await get_user_by_email(session, payload.email)
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")

    user = User(
        email=payload.email.lower(),
        hashed_password=hash_password(payload.password),
        role=Role.USER.value,
        telegram_chat_id=payload.telegram_chat_id,
    )
    session.add(user)
    await session.flush()
    session.add(UserSettings(user_id=user.id))
    await audit(
        session,
        action="user.registered",
        resource_type="user",
        actor_user_id=user.id,
        resource_id=str(user.id),
        ip_address=request.client.host if request.client else None,
    )
    await session.commit()
    await session.refresh(user)
    return user


@router.post("/login", response_model=TokenOut)
async def login(
    payload: LoginIn,
    request: Request,
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(settings_dep),
) -> TokenOut:
    user = await get_user_by_email(session, payload.email)
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="User is inactive")

    await audit(
        session,
        action="user.login",
        resource_type="user",
        actor_user_id=user.id,
        resource_id=str(user.id),
        ip_address=request.client.host if request.client else None,
    )
    await session.commit()
    return TokenOut(access_token=create_access_token(str(user.id), Role(user.role), settings))

