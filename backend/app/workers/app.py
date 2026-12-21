"""Очередь фоновых задач (Procrastinate поверх Postgres).

Запуск воркера: `make worker`. Задачи сбора и векторизации появятся в задачах 4–5 и 8.
"""

import logging

import procrastinate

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
