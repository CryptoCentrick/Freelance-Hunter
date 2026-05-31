import asyncio
import random
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

import httpx

from app.core.config import Settings, get_settings
from app.core.logging import get_logger
from app.database.models import PlatformName
from app.utils.retry import retry_async

logger = get_logger(__name__)


@dataclass(frozen=True)
class NormalizedOpportunity:
    platform: PlatformName
    external_id: str
    title: str
    description: str
    budget: float | None
    currency: str | None
    url: str
    client_name: str | None = None
    client_rating: float | None = None
    posted_at: datetime | None = None
    proposal_count: int | None = None
    category: str | None = None
    skills: list[str] = field(default_factory=list)
    location: str | None = None
    raw_data: dict[str, Any] = field(default_factory=dict)


class RateLimiter:
    def __init__(self, min_delay: float, max_delay: float) -> None:
        self.min_delay = min_delay
        self.max_delay = max_delay
        self._lock = asyncio.Lock()

    async def wait(self) -> None:
        async with self._lock:
            await asyncio.sleep(random.uniform(self.min_delay, self.max_delay))


class PlatformAgent(ABC):
    platform: PlatformName

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.rate_limiter = RateLimiter(
            self.settings.scraper_min_delay_seconds,
            self.settings.scraper_max_delay_seconds,
        )

    async def fetch(self, url: str) -> str:
        async def do_fetch() -> str:
            await self.rate_limiter.wait()
            async with httpx.AsyncClient(
                timeout=self.settings.scraper_timeout_seconds,
                follow_redirects=True,
                headers={"User-Agent": self.settings.scraper_user_agent},
            ) as client:
                response = await client.get(url)
                if response.status_code in {401, 403, 429}:
                    raise RuntimeError(f"{self.platform.value} refused request: {response.status_code}")
                response.raise_for_status()
                return response.text

        return await retry_async(
            do_fetch,
            attempts=self.settings.scraper_max_retries,
            base_delay=self.settings.scraper_min_delay_seconds,
        )

    async def discover(self, keywords: list[str], limit: int = 25) -> list[NormalizedOpportunity]:
        opportunities: list[NormalizedOpportunity] = []
        for url in self.search_urls(keywords):
            try:
                html = await self.fetch(url)
                opportunities.extend(self.parse(html, source_url=url))
                if len(opportunities) >= limit:
                    break
            except Exception as exc:  # noqa: BLE001 - agent must fail gracefully
                logger.warning(
                    "agent_discovery_failed",
                    platform=self.platform.value,
                    url=url,
                    error=str(exc),
                )
        deduped = {item.external_id: item for item in opportunities}
        return list(deduped.values())[:limit]

    @abstractmethod
    def search_urls(self, keywords: list[str]) -> list[str]:
        raise NotImplementedError

    @abstractmethod
    def parse(self, html: str, source_url: str) -> list[NormalizedOpportunity]:
        raise NotImplementedError

