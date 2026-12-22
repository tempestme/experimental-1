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


@queue.periodic(cron="*/5 * * * *")
@queue.task(name="retry_stalled_jobs", queueing_lock="retry_stalled_jobs")
async def retry_stalled_jobs(timestamp: int) -> int:
    """Вернуть в очередь задачи, зависшие в статусе «выполняется».

    Так бывает, если воркер умер посреди задачи (сон ноутбука, обрыв сети): задача остаётся
    «doing», и лента навсегда заблокирована. Зависшей считаем задачу, у воркера которой
    нет признаков жизни больше 5 минут.
    """
    stalled = await queue.job_manager.get_stalled_jobs(seconds_since_heartbeat=300)
    count = 0
    for job in stalled:
        logger.warning("retrying stalled job %s %s", job.id, job.task_name)
        await queue.job_manager.retry_job(job)
        count += 1
    return count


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


@queue.task(name="reextract_feed")
async def reextract_feed_task(feed_id: str) -> dict:
    """Переизвлечь тексты ленты из сохранённого HTML (после изменения правил)."""
    from app.db.session import SessionLocal
    from app.ingest.collect import reextract_feed

    async with SessionLocal() as session:
        return await reextract_feed(session, uuid.UUID(feed_id))


async def enqueue_reextract(feed_id: uuid.UUID) -> bool:
    key = f"feed:{feed_id}"
    await queue.connector.open_async()
    try:
        await reextract_feed_task.configure(lock=key, queueing_lock=key + ":reextract").defer_async(
            feed_id=str(feed_id)
        )
    except AlreadyEnqueued:
        return False
    return True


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
