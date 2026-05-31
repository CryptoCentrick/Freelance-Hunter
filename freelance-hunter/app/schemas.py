import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, EmailStr, Field, HttpUrl

from app.database.models import JobStatus, PlatformName


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)
    telegram_chat_id: str | None = None


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: EmailStr
    role: str
    is_active: bool
    telegram_chat_id: str | None
    created_at: datetime


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class OpportunityIn(BaseModel):
    platform: PlatformName
    external_id: str
    title: str = Field(min_length=3, max_length=500)
    description: str = Field(min_length=10, max_length=12000)
    budget: float | None = Field(default=None, ge=0)
    currency: str | None = Field(default=None, max_length=12)
    url: HttpUrl
    client_name: str | None = None
    client_rating: float | None = Field(default=None, ge=0, le=5)
    posted_at: datetime | None = None
    proposal_count: int | None = Field(default=None, ge=0)
    category: str | None = None
    skills: list[str] = Field(default_factory=list)
    location: str | None = None
    raw_data: dict[str, Any] = Field(default_factory=dict)


class JobOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    platform: PlatformName
    external_id: str
    title: str
    description: str
    budget: float | None
    currency: str | None
    url: str
    client_name: str | None
    client_rating: float | None
    posted_at: datetime | None
    proposal_count: int | None
    category: str | None
    skills: list[str]
    location: str | None
    status: JobStatus
    scam_score: float
    local_score: float
    rejection_reason: str | None
    created_at: datetime


class AnalysisOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    job_id: uuid.UUID
    model: str
    summary: str
    opportunity_score: float
    reasoning: str
    proposal_draft: str
    risk_analysis: str
    created_at: datetime


class JobDetailOut(JobOut):
    analysis: AnalysisOut | None = None


class SettingsIn(BaseModel):
    keywords: list[str] = Field(default_factory=list)
    min_budget: float = Field(default=75.0, ge=0)
    platforms: list[PlatformName] = Field(default_factory=list)
    telegram_enabled: bool = True
    min_alert_score: float = Field(default=70.0, ge=0, le=100)


class SettingsOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: uuid.UUID
    keywords: list[str]
    min_budget: float
    platforms: list[str]
    telegram_enabled: bool
    min_alert_score: float


class MetricsOut(BaseModel):
    jobs_found_today: int
    average_score: float
    platform_breakdown: dict[str, int]
    alerted_today: int

