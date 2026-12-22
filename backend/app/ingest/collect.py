"""Сбор одной ленты: ссылки → правила → загрузка → извлечение → оригиналы → журнал сбора."""

import asyncio
import gzip
import logging
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.db.models import Article, Feed, FeedRun, Outlet
from app.ingest.discover import Link, discover
from app.ingest.extract import extract, make_excerpt
from app.ingest.fetcher import Fetcher, make_client
from app.ingest.rules import skip_after_extract, skip_before_fetch

logger = logging.getLogger(__name__)

MAX_FETCH_ATTEMPTS = 3
MIN_TEXT_CHARS = 100  # меньше — считаем, что текст не извлёкся


def _now() -> datetime:
    return datetime.now(UTC)


def _save_raw(raw_dir: Path, outlet_slug: str, article_id: uuid.UUID, page: str) -> None:
    folder = raw_dir / outlet_slug
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{article_id}.html.gz").write_bytes(gzip.compress(page.encode(), 6))


async def collect_feed(
    session: AsyncSession,
    feed_id: uuid.UUID,
    trigger: str = "manual",
    *,
    client: httpx.AsyncClient | None = None,
    delay: float | None = None,
) -> FeedRun:
    """Собирает ленту и возвращает запись журнала. Ошибки одного материала не роняют сбор."""
    settings = get_settings()
    feed = await session.get(Feed, feed_id)
    if feed is None:
        raise ValueError(f"Лента {feed_id} не найдена")
    outlet = await session.get(Outlet, feed.outlet_id)
    run = FeedRun(
        feed_id=feed.id,
        trigger=trigger,
        started_at=_now(),
        **dict.fromkeys(("links_total", "links_new", "fetched_ok", "failed", "skipped"), 0),
    )
    session.add(run)
    await session.commit()

    own_client = client is None
    client = client or make_client()
    fetcher = Fetcher(client, settings.ingest_delay_seconds if delay is None else delay)
    try:
        if not outlet.is_active:
            raise RuntimeError("издание отключено")
        await _collect(session, feed, outlet, run, fetcher, Path(settings.raw_dir))
        feed.last_success_at = _now()
        feed.last_error = None
    except Exception as exc:  # ошибка всей ленты: недоступна, не разобралась
        logger.exception("feed %s failed", feed.name)
        await session.rollback()
        await session.refresh(feed)
        await session.refresh(run)
        run.error = feed.last_error = f"{type(exc).__name__}: {exc}"[:1000]
    finally:
        if own_client:
            await client.aclose()
    feed.last_polled_at = run.finished_at = _now()
    feed.next_poll_at = run.finished_at + timedelta(minutes=feed.poll_minutes)
    await session.commit()
    return run


async def _collect(
    session: AsyncSession,
    feed: Feed,
    outlet: Outlet,
    run: FeedRun,
    fetcher: Fetcher,
    raw_dir: Path,
) -> None:
    config = feed.config or {}
    response = await fetcher.get(feed.url)
    response.raise_for_status()
    links = discover(feed.kind, response.content, str(response.url), config)

    # Одна ссылка — один оригинал, даже если в ленте она встречается дважды.
    unique: dict[str, Link] = {}
    for link in links:
        unique.setdefault(link.canonical_url, link)
    run.links_total = len(unique)

    known = {
        a.canonical_url: a
        for a in (
            await session.scalars(select(Article).where(Article.canonical_url.in_(unique)))
        ).all()
    }
    # Догружаем найденные, но не загруженные из-за лимита на сбор, и ошибки (до 3 попыток).
    retry = [
        a
        for a in known.values()
        if a.status == "discovered"
        or (a.status == "failed" and a.fetch_attempts < MAX_FETCH_ATTEMPTS)
    ]
    new_links = [link for key, link in unique.items() if key not in known]
    run.links_new = len(new_links)

    to_fetch: list[tuple[Article, Link | None]] = []
    for link in new_links:
        article = Article(
            id=uuid.uuid4(),
            outlet_id=outlet.id,
            feed_id=feed.id,
            url=link.url,
            canonical_url=link.canonical_url,
            title=link.title or None,
            published_at=link.published_at,
            language=outlet.language,
            status="discovered",
            fetch_attempts=0,
        )
        session.add(article)
        if reason := skip_before_fetch(link, config):
            article.status, article.skip_reason = "skipped", reason
            run.skipped += 1
        else:
            to_fetch.append((article, link))
    to_fetch += [(a, None) for a in retry]
    await session.commit()

    # Сначала самые свежие; за один сбор — не больше ingest_max_per_run страниц.
    to_fetch.sort(key=lambda x: x[0].published_at or datetime.min.replace(tzinfo=UTC), reverse=True)
    limit = get_settings().ingest_max_per_run
    for article, _link in to_fetch[:limit]:
        await _fetch_article(session, article, outlet, config, run, fetcher, raw_dir)
        await session.commit()


async def _fetch_article(
    session: AsyncSession,
    article: Article,
    outlet: Outlet,
    config: dict,
    run: FeedRun,
    fetcher: Fetcher,
    raw_dir: Path,
) -> None:
    if not await fetcher.allowed(article.url):
        article.status, article.skip_reason = "skipped", "robots.txt запрещает загрузку"
        run.skipped += 1
        return
    article.fetch_attempts += 1
    try:
        r = await fetcher.get(article.url)
        r.raise_for_status()
        page = r.text
        article.fetched_at = _now()
        data = await asyncio.to_thread(extract, page, article.url, config)
    except Exception as exc:
        article.status, article.last_error = "failed", f"{type(exc).__name__}: {exc}"[:500]
        run.failed += 1
        return

    try:
        await asyncio.to_thread(_save_raw, raw_dir, outlet.slug, article.id, page)
    except OSError as exc:  # не сохранили HTML — не повод терять оригинал
        logger.warning("raw html not saved for %s: %s", article.url, exc)

    if len(data.text) < MIN_TEXT_CHARS:
        article.status = "failed"
        article.last_error = f"текст не извлёкся ({len(data.text)} символов)"
        run.failed += 1
        return
    if reason := skip_after_extract(data.text, config):
        article.status, article.skip_reason = "skipped", reason
        run.skipped += 1
        return

    article.title = article.title or data.title or None
    article.full_text = data.text
    article.excerpt = make_excerpt(article.title or "", data.text)
    article.author = data.author
    article.published_at = article.published_at or data.published_at
    article.content_hash = data.content_hash
    article.status, article.last_error = "extracted", None
    run.fetched_ok += 1


async def reextract_feed(session: AsyncSession, feed_id: uuid.UUID) -> dict[str, int]:
    """Заново извлечь текст оригиналов ленты из сохранённого HTML, без загрузки с сайта.

    Нужно после изменения правил ленты (например, вырезания сносок). Работает для оригиналов,
    у которых сырой HTML ещё хранится (7 дней).
    """
    feed = await session.get(Feed, feed_id)
    outlet = await session.get(Outlet, feed.outlet_id)
    config = feed.config or {}
    raw_dir = Path(get_settings().raw_dir)
    result = {"updated": 0, "skipped": 0, "no_html": 0}
    rows = await session.scalars(
        select(Article).where(
            Article.feed_id == feed.id, Article.status.in_(["extracted", "skipped"])
        )
    )
    for article in rows.all():
        path = raw_dir / outlet.slug / f"{article.id}.html.gz"
        if not path.exists():
            if article.status == "extracted":
                result["no_html"] += 1
            continue
        if article.status == "skipped" and article.full_text is None and article.fetched_at is None:
            continue  # пропущен до загрузки (по адресу или рубрике) — нечего переизвлекать
        page = gzip.decompress(path.read_bytes()).decode()
        data = await asyncio.to_thread(extract, page, article.url, config)
        if reason := skip_after_extract(data.text, config):
            article.status, article.skip_reason = "skipped", reason
            result["skipped"] += 1
            continue
        article.full_text = data.text
        article.excerpt = make_excerpt(article.title or "", data.text)
        article.content_hash = data.content_hash
        article.status, article.skip_reason = "extracted", None
        result["updated"] += 1
    await session.commit()
    return result
