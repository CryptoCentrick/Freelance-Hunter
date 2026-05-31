import asyncio
import random
from collections.abc import Awaitable, Callable
from typing import TypeVar

T = TypeVar("T")


async def retry_async(
    operation: Callable[[], Awaitable[T]],
    *,
    attempts: int,
    base_delay: float = 1.0,
    max_delay: float = 30.0,
) -> T:
    last_error: Exception | None = None
    for attempt in range(1, attempts + 1):
        try:
            return await operation()
        except Exception as exc:  # noqa: BLE001 - caller controls retry boundary
            last_error = exc
            if attempt == attempts:
                break
            jitter = random.uniform(0.1, 0.8)
            delay = min(max_delay, base_delay * (2 ** (attempt - 1)) + jitter)
            await asyncio.sleep(delay)
    assert last_error is not None
    raise last_error

