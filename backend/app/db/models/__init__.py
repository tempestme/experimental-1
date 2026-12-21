"""ORM-модели. Каждая новая модель импортируется здесь, чтобы её видел Alembic."""

from app.db.base import Base
from app.db.models.ingest import SCHEDULE_ENABLED, Article, Feed, FeedRun, Outlet, Setting

__all__ = ["SCHEDULE_ENABLED", "Article", "Base", "Feed", "FeedRun", "Outlet", "Setting"]
