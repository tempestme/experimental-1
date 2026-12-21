"""ORM-модели. Каждая новая модель импортируется здесь, чтобы её видел Alembic."""

from app.db.base import Base

__all__ = ["Base"]
