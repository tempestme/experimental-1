import asyncio
import contextlib
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI
from fastapi.responses import JSONResponse, RedirectResponse
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.admin import setup_admin
from app.config import get_settings
from app.db.session import engine, get_session
from app.workers.app import queue
from app.workers.supervisor import supervise

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """При старте: синхронизировать правила лент из кода; если WORKER_IN_API — запустить воркер."""
    try:
        from app.seed import main as run_seed

        await asyncio.to_thread(run_seed)
    except Exception:  # без seed API всё равно должен подняться
        logging.getLogger(__name__).exception("seed on startup failed")
    worker = None
    if get_settings().worker_in_api:
        await queue.connector.open_async()
        worker = asyncio.create_task(
            supervise(lambda: queue.run_worker_async(install_signal_handlers=False))
        )
    yield
    if worker:
        worker.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await worker
    await queue.connector.close_async()


app = FastAPI(title="News backend", lifespan=lifespan)
setup_admin(app, engine)

Session = Annotated[AsyncSession, Depends(get_session)]


@app.get("/", include_in_schema=False)
async def root() -> RedirectResponse:
    return RedirectResponse("/admin/ingest")


@app.get("/health")
async def health(session: Session) -> JSONResponse:
    """Жив ли сервис, доступна ли база с pgvector и работает ли воркер фоновых задач."""
    try:
        has_vector = await session.scalar(
            text("select exists(select 1 from pg_extension where extname = 'vector')")
        )
        workers = await session.scalar(
            text(
                "SELECT count(*) FROM procrastinate_workers "
                "WHERE last_heartbeat > now() - interval '1 minute'"
            )
        )
    except Exception as exc:  # база недоступна
        return JSONResponse({"status": "error", "db": str(exc)[:200]}, status_code=503)
    return JSONResponse(
        {"status": "ok", "db": "ok", "pgvector": bool(has_vector), "worker": bool(workers)}
    )
