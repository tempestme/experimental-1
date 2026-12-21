"""Очередь фоновых задач (Procrastinate поверх Postgres).

Запуск отдельным процессом: `make worker`. Локально воркер можно запускать прямо в API
(настройка WORKER_IN_API, по умолчанию включена) — тогда хватает `make api`.
"""

import logging
import uuid

import procrastinate
from procrastinate.exceptions import AlreadyEnqueued

from app.config import get_settings

logger = logging.getLogger(__name__)

queue = procrastinate.App(
    connector=procrastinate.PsycopgConnector(conninfo=get_settings().database_url),
)


@queue.periodic(cron="*/10 * * * *")
@queue.task(name="heartbeat", queueing_lock="heartbeat")
async def heartbeat(timestamp: int) -> None:
    """Пустая периодическая задача: показывает в логах, что воркер жив."""
    logger.info("worker heartbeat %s", timestamp)


@queue.task(name="collect_feed")
async def collect_feed_task(feed_id: str, trigger: str = "manual") -> dict:
    """Собрать одну ленту. Одновременно для одной ленты выполняется не больше одного сбора."""
    from app.db.session import SessionLocal
    from app.ingest.collect import collect_feed

    async with SessionLocal() as session:
        run = await collect_feed(session, uuid.UUID(feed_id), trigger)
        return {
            "new": run.links_new,
            "ok": run.fetched_ok,
            "failed": run.failed,
            "skipped": run.skipped,
            "error": run.error,
        }


async def enqueue_collect(feed_id: uuid.UUID, trigger: str = "manual") -> bool:
    """Поставить сбор ленты в очередь. False — сбор этой ленты уже ждёт в очереди."""
    key = f"feed:{feed_id}"
    await queue.connector.open_async()  # идемпотентно: пул открывается один раз
    try:
        await collect_feed_task.configure(lock=key, queueing_lock=key).defer_async(
            feed_id=str(feed_id), trigger=trigger
        )
    except AlreadyEnqueued:
        return False
    return True
