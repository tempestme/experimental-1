from typing import Annotated

from fastapi import Depends, FastAPI
from fastapi.responses import JSONResponse, RedirectResponse
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.admin import setup_admin
from app.db.session import engine, get_session

app = FastAPI(title="News backend")
setup_admin(app, engine)

Session = Annotated[AsyncSession, Depends(get_session)]


@app.get("/", include_in_schema=False)
async def root() -> RedirectResponse:
    return RedirectResponse("/admin/ingest")


@app.get("/health")
async def health(session: Session) -> JSONResponse:
    """Жив ли сервис и доступна ли база с расширением pgvector."""
    try:
        has_vector = await session.scalar(
            text("select exists(select 1 from pg_extension where extname = 'vector')")
        )
    except Exception as exc:  # база недоступна
        return JSONResponse({"status": "error", "db": str(exc)[:200]}, status_code=503)
    return JSONResponse({"status": "ok", "db": "ok", "pgvector": bool(has_vector)})
