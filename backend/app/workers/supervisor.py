"""Воркер внутри API под присмотром: если он упал, перезапускаем.

Зачем: воркер держит постоянное соединение с базой (LISTEN/NOTIFY). Если оно рвётся —
сон ноутбука, перезапуск пулера Supabase, пропала сеть, — воркер завершается с ошибкой.
Без присмотра API продолжал работать, кнопка ставила задачи в очередь, а выполнять их
было некому (случай 22.12.2026: задачи висели в очереди несколько часов).
"""

import asyncio
import logging
import time
from collections.abc import Awaitable, Callable

logger = logging.getLogger(__name__)

MAX_BACKOFF_SECONDS = 60.0
HEALTHY_RUN_SECONDS = 300.0  # проработал дольше — следующий сбой начинаем с короткой паузы


async def supervise(
    run_worker: Callable[[], Awaitable[None]],
    *,
    first_backoff: float = 2.0,
    sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    clock: Callable[[], float] = time.monotonic,
) -> None:
    """Запускает воркер и перезапускает его после любой ошибки, с паузой до 60 с.

    Останавливается только отменой задачи (при остановке API).
    """
    backoff = first_backoff
    while True:
        started = clock()
        try:
            logger.info("starting embedded worker")
            await run_worker()
            logger.warning("embedded worker stopped by itself; restarting")
        except asyncio.CancelledError:
            raise
        except Exception:
            if clock() - started > HEALTHY_RUN_SECONDS:
                backoff = first_backoff
            logger.exception("embedded worker crashed; restarting in %.0f s", backoff)
        await sleep(backoff)
        backoff = min(backoff * 2, MAX_BACKOFF_SECONDS)
