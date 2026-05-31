import asyncio
import signal

from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.core.config import get_settings
from app.core.logging import configure_logging, get_logger
from app.scheduler.jobs import discovery_job

logger = get_logger(__name__)


async def main() -> None:
    settings = get_settings()
    configure_logging(settings.debug)
    scheduler = AsyncIOScheduler(timezone="UTC")
    scheduler.add_job(discovery_job, "interval", minutes=15, id="discovery", max_instances=1)
    scheduler.start()
    logger.info("scheduler_started")

    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, stop.set)
        except NotImplementedError:
            pass
    await stop.wait()
    scheduler.shutdown(wait=True)


if __name__ == "__main__":
    asyncio.run(main())
