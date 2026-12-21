"""Сбор: издания, ленты, оригиналы, журнал сборов. Термины — docs/glossary.md."""

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

FEED_KINDS = ("rss", "sitemap", "html_list")
FEED_MODES = ("auto", "manual")
ARTICLE_STATUSES = ("discovered", "fetched", "extracted", "failed", "skipped")
RUN_TRIGGERS = ("schedule", "manual")


def _in(column: str, values: tuple[str, ...]) -> str:
    return f"{column} IN ({', '.join(repr(v) for v in values)})"


def _uuid_pk() -> Mapped[uuid.UUID]:
    return mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid()
    )


def _created_at() -> Mapped[datetime]:
    return mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class Outlet(Base):
    """Издание — СМИ, с которого собираем материалы."""

    __tablename__ = "outlet"

    id: Mapped[uuid.UUID] = _uuid_pk()
    slug: Mapped[str] = mapped_column(String(64), unique=True)
    name: Mapped[str] = mapped_column(String(200))
    homepage_url: Mapped[str] = mapped_column(Text)
    country: Mapped[str | None] = mapped_column(String(2))
    language: Mapped[str] = mapped_column(String(8), server_default="ru")
    is_active: Mapped[bool] = mapped_column(server_default="true")
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = _created_at()

    feeds: Mapped[list["Feed"]] = relationship(back_populates="outlet", order_by="Feed.name")

    def __str__(self) -> str:
        return self.name


class Feed(Base):
    """Лента — точка сбора у издания: RSS, карта сайта или страница-список."""

    __tablename__ = "feed"
    __table_args__ = (
        UniqueConstraint("outlet_id", "url"),
        CheckConstraint(_in("kind", FEED_KINDS), name="kind"),
        CheckConstraint(_in("mode", FEED_MODES), name="mode"),
        CheckConstraint("poll_minutes >= 5", name="poll_minutes"),
    )

    id: Mapped[uuid.UUID] = _uuid_pk()
    outlet_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("outlet.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(200))
    kind: Mapped[str] = mapped_column(String(16))
    url: Mapped[str] = mapped_column(Text)
    # Правила ленты: исключения, селекторы, использовать ли автора и т.п. (см. seed.py).
    config: Mapped[dict[str, Any]] = mapped_column(JSONB, server_default="{}")
    # auto — по расписанию (если сбор по расписанию включён), manual — только по кнопке.
    mode: Mapped[str] = mapped_column(String(8), server_default="auto")
    poll_minutes: Mapped[int] = mapped_column(Integer, server_default="15")
    next_poll_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_polled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_success_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_error: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = _created_at()

    outlet: Mapped[Outlet] = relationship(back_populates="feeds")

    def __str__(self) -> str:
        return self.name


class Article(Base):
    """Оригинал — одна статья одного издания в том виде, как мы её собрали."""

    __tablename__ = "article"
    __table_args__ = (
        CheckConstraint(_in("status", ARTICLE_STATUSES), name="status"),
        Index("ix_article_outlet_published", "outlet_id", "published_at"),
        Index("ix_article_status", "status"),
    )

    id: Mapped[uuid.UUID] = _uuid_pk()
    outlet_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("outlet.id", ondelete="CASCADE"))
    feed_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("feed.id", ondelete="SET NULL"))
    url: Mapped[str] = mapped_column(Text)
    canonical_url: Mapped[str] = mapped_column(Text, unique=True)
    title: Mapped[str | None] = mapped_column(Text)
    excerpt: Mapped[str | None] = mapped_column(Text)  # лид
    full_text: Mapped[str | None] = mapped_column(Text)
    author: Mapped[str | None] = mapped_column(Text)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    language: Mapped[str | None] = mapped_column(String(8))
    discovered_at: Mapped[datetime] = _created_at()
    fetched_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    content_hash: Mapped[str | None] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(16), server_default="discovered")
    skip_reason: Mapped[str | None] = mapped_column(Text)
    fetch_attempts: Mapped[int] = mapped_column(Integer, server_default="0")
    last_error: Mapped[str | None] = mapped_column(Text)

    outlet: Mapped[Outlet] = relationship()
    feed: Mapped[Feed | None] = relationship()

    def __str__(self) -> str:
        return self.title or self.canonical_url


class FeedRun(Base):
    """Один сбор одной ленты: сколько ссылок нашли, загрузили, пропустили."""

    __tablename__ = "feed_run"
    __table_args__ = (
        CheckConstraint(_in("trigger", RUN_TRIGGERS), name="trigger"),
        Index("ix_feed_run_feed_started", "feed_id", "started_at"),
    )

    id: Mapped[uuid.UUID] = _uuid_pk()
    feed_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("feed.id", ondelete="CASCADE"))
    trigger: Mapped[str] = mapped_column(String(16))
    started_at: Mapped[datetime] = _created_at()
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    links_total: Mapped[int] = mapped_column(Integer, server_default="0")
    links_new: Mapped[int] = mapped_column(Integer, server_default="0")
    fetched_ok: Mapped[int] = mapped_column(Integer, server_default="0")
    failed: Mapped[int] = mapped_column(Integer, server_default="0")
    skipped: Mapped[int] = mapped_column(Integer, server_default="0")
    error: Mapped[str | None] = mapped_column(Text)

    feed: Mapped[Feed] = relationship()


class Setting(Base):
    """Настройка системы: ключ → значение JSON."""

    __tablename__ = "setting"

    key: Mapped[str] = mapped_column(String(100), primary_key=True)
    value: Mapped[Any] = mapped_column(JSONB)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


# Ключи настроек
SCHEDULE_ENABLED = "ingest.schedule_enabled"
