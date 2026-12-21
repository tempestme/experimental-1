import os

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

os.environ.setdefault("ADMIN_USERNAME", "admin")
os.environ.setdefault("ADMIN_PASSWORD", "test-password")
os.environ.setdefault("ADMIN_SECRET_KEY", "test-secret")

from app.config import get_settings  # noqa: E402

TABLES = "article, feed_run, feed, outlet, setting, procrastinate_jobs"


@pytest.fixture
def db():
    """Синхронная сессия к тестовой базе; таблицы предметной области очищаются до и после."""
    engine = create_engine(get_settings().sqlalchemy_url)
    with engine.begin() as conn:
        conn.execute(text(f"TRUNCATE {TABLES} CASCADE"))
    with Session(engine) as session:
        yield session
    with engine.begin() as conn:
        conn.execute(text(f"TRUNCATE {TABLES} CASCADE"))
    engine.dispose()
