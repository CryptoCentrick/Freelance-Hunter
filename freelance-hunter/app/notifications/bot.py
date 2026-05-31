import asyncio

from app.core.config import get_settings
from app.core.logging import configure_logging, get_logger

logger = get_logger(__name__)


async def main() -> None:
    settings = get_settings()
    configure_logging(settings.debug)
    if not settings.telegram_bot_token:
        logger.warning("telegram_bot_token_missing")
        return
    logger.info(
        "telegram_bot_ready",
        mode="webhook-client-layer",
        note="Use Telegram webhook updates against /api/jobs save/ignore endpoints.",
    )
    await asyncio.Event().wait()


if __name__ == "__main__":
    asyncio.run(main())

