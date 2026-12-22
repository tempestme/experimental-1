"""Сбор: критерии приёмки задачи 4 на подменённой сети и реальных страницах изданий."""

import gzip
from datetime import UTC
from pathlib import Path

import httpx
import pytest
from sqlalchemy import func, select

from app.config import get_settings
from app.db.models import Article, Feed, FeedRun, Outlet
from app.db.session import SessionLocal
from app.ingest.collect import collect_feed
from app.ingest.extract import extract, make_excerpt
from app.ingest.fetcher import make_client
from app.seed import OUTLETS, seed

FIXTURES = Path(__file__).parent / "fixtures" / "pages"


def page(slug: str) -> str:
    return gzip.decompress((FIXTURES / f"{slug}.html.gz").read_bytes()).decode()


def rss(items: list[tuple[str, str, str]]) -> str:
    """items: (ссылка, заголовок, рубрика)."""
    body = "".join(
        f"<item><title>{t}</title><link>{u}</link><category>{c}</category>"
        f"<pubDate>Sun, 20 Dec 2026 10:00:00 +0000</pubDate></item>"
        for u, t, c in items
    )
    return (
        f'<?xml version="1.0"?><rss version="2.0"><channel><title>x</title>{body}</channel></rss>'
    )


class FakeWeb:
    """Подменённый интернет: адрес → (код, тело)."""

    def __init__(self, routes: dict[str, tuple[int, str]]):
        self.routes = routes
        self.requests: list[str] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        url = str(request.url)
        self.requests.append(url)
        if url in self.routes:
            code, body = self.routes[url]
            return httpx.Response(code, text=body)
        if url.endswith("/robots.txt"):
            return httpx.Response(404)
        return httpx.Response(404, text="not found")

    def client(self) -> httpx.AsyncClient:
        return make_client(httpx.MockTransport(self))


@pytest.fixture
def raw_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(get_settings(), "raw_dir", str(tmp_path))
    return tmp_path


async def feed_of(slug: str) -> Feed:
    async with SessionLocal() as s:
        return await s.scalar(select(Feed).join(Outlet).where(Outlet.slug == slug))


async def collect(slug: str, web: FakeWeb) -> FeedRun:
    feed = await feed_of(slug)
    async with SessionLocal() as s, web.client() as client:
        return await collect_feed(s, feed.id, "manual", client=client, delay=0)


async def articles(slug: str) -> dict[str, Article]:
    async with SessionLocal() as s:
        rows = await s.scalars(select(Article).join(Outlet).where(Outlet.slug == slug))
        return {a.canonical_url: a for a in rows}


MEDUZA = "https://meduza.io"
A = f"{MEDUZA}/news/2026/12/20/a"
WAR = f"{MEDUZA}/feature/2026/12/20/voyna"
BROKEN = f"{MEDUZA}/news/2026/12/20/broken"


def meduza_web() -> FakeWeb:
    feed = rss(
        [
            (A, "Ле Пен пообещала продолжить поставки", "Новости"),
            (A + "?utm_source=rss&utm_medium=feed", "Дубль с меткой", "Новости"),
            (WAR, "Война. День 1031-й", "Истории"),
            (BROKEN, "Битая ссылка", "Новости"),
        ]
    )
    return FakeWeb(
        {
            f"{MEDUZA}/rss/all": (200, feed),
            A: (200, page("meduza")),
            BROKEN: (500, "server error"),
        }
    )


async def test_collect_creates_articles_skips_and_fails(db, raw_dir):
    seed(db)
    run = await collect("meduza", meduza_web())

    assert run.error is None
    assert (run.links_total, run.links_new) == (3, 3)  # дубль с utm_ — та же ссылка
    assert (run.fetched_ok, run.skipped, run.failed) == (1, 1, 1)

    arts = await articles("meduza")
    assert set(arts) == {
        "https://meduza.io/news/2026/12/20/a",
        WAR.replace("https://", "https://"),
        BROKEN,
    }
    a = arts["https://meduza.io/news/2026/12/20/a"]
    assert a.status == "extracted"
    assert "Марин" in a.full_text and len(a.full_text) > 1000
    assert a.excerpt.startswith("Ле Пен пообещала") and len(a.excerpt) <= 1200
    assert a.author is None  # у Медузы в поле автора название издания
    assert a.published_at.astimezone(UTC).isoformat().startswith("2026-12-20T10:00")
    assert a.content_hash and len(a.content_hash) == 64
    assert (raw_dir / "meduza" / f"{a.id}.html.gz").exists()

    assert arts[WAR].status == "skipped" and "voyna" in arts[WAR].skip_reason
    assert arts[BROKEN].status == "failed" and arts[BROKEN].fetch_attempts == 1

    feed = await feed_of("meduza")
    assert feed.last_success_at and feed.last_error is None and feed.next_poll_at


async def test_second_run_makes_no_duplicates_and_retries_failed(db, raw_dir):
    seed(db)
    await collect("meduza", meduza_web())
    web = meduza_web()
    run = await collect("meduza", web)

    assert run.links_new == 0 and run.fetched_ok == 0
    assert run.failed == 1  # битая ссылка — повторная попытка
    assert A not in web.requests  # уже собранное не загружаем
    async with SessionLocal() as s:
        assert await s.scalar(select(func.count()).select_from(Article)) == 3
    assert (await articles("meduza"))[BROKEN].fetch_attempts == 2

    await collect("meduza", meduza_web())
    run = await collect("meduza", meduza_web())  # после 3 попыток — больше не пробуем
    assert run.failed == 0


async def test_unreachable_feed_records_error(db, raw_dir):
    seed(db)
    run = await collect("meduza", FakeWeb({f"{MEDUZA}/rss/all": (503, "down")}))
    assert run.error and "503" in run.error and run.finished_at
    feed = await feed_of("meduza")
    assert feed.last_error == run.error and feed.last_success_at is None


async def test_category_exclusion_fontanka(db, raw_dir):
    seed(db)
    base = "https://www.fontanka.ru"
    food, crime = f"{base}/2026/12/21/1", f"{base}/2026/12/21/2"
    web = FakeWeb(
        {
            f"{base}/rss-feeds/rss.xml": (
                200,
                rss([(food, "Как выбрать ёлку", "Еда"), (crime, "Задержали", "Происшествия")]),
            ),
            crime: (200, page("fontanka")),
        }
    )
    run = await collect("fontanka", web)
    assert (run.fetched_ok, run.skipped) == (1, 1)
    arts = await articles("fontanka")
    assert "Еда" in arts["https://fontanka.ru/2026/12/21/1"].skip_reason
    assert arts["https://fontanka.ru/2026/12/21/2"].author  # у Фонтанки реальные авторы


async def test_doxa_list_page_sorting_and_banner(db, raw_dir):
    seed(db)
    base = "https://doxa.team"
    pinned, fresh = f"{base}/news/2025-09-30-pinned", f"{base}/news/2026-12-18-fresh"
    links = '<a href="/news/2025-09-30-pinned">old</a><a href="/news/2026-12-18-fresh">new</a>'
    links += '<a href="/articles/guide">guide</a><a href="/about">about</a>'
    web = FakeWeb(
        {
            f"{base}/news": (200, f"<html><body>{links}</body></html>"),
            pinned: (200, page("doxa")),
            fresh: (200, page("doxa")),
        }
    )
    run = await collect("doxa", web)
    assert run.links_total == 2  # /articles/ и /about не подходят под шаблон
    assert web.requests.index(fresh) < web.requests.index(pinned)  # свежий раньше закреплённого
    text = (await articles("doxa"))["https://doxa.team/news/2026-12-18-fresh"].full_text
    assert not text.startswith("Если вы находитесь в России")
    assert "Подробнее о том, что можно и нельзя" not in text
    assert text.startswith("Издание CNN")


async def test_robots_disallow_is_respected(db, raw_dir):
    seed(db)
    web = meduza_web()
    web.routes[f"{MEDUZA}/robots.txt"] = (200, "User-agent: *\nDisallow: /news/\n")
    run = await collect("meduza", web)
    assert A not in web.requests
    assert run.fetched_ok == 0
    assert "robots" in (await articles("meduza"))["https://meduza.io/news/2026/12/20/a"].skip_reason


async def test_inactive_outlet_is_not_collected(db, raw_dir):
    seed(db)
    db.scalar(select(Outlet).where(Outlet.slug == "meduza")).is_active = False
    db.commit()
    web = meduza_web()
    run = await collect("meduza", web)
    assert "отключено" in run.error and web.requests == []


@pytest.mark.parametrize("slug", [o["slug"] for o in OUTLETS])
def test_extraction_on_real_pages(slug):
    """Реальные страницы каждого издания из разведки: текст извлекается, правила работают."""
    config = next(o for o in OUTLETS if o["slug"] == slug)["feeds"][0]["config"]
    data = extract(page(slug), f"https://example.org/{slug}", config)
    if slug == "tvrain":  # в образце — выпуск передачи с коротким анонсом (такие исключаем)
        assert len(data.text) > 100
    else:
        assert len(data.text) >= 1000, (slug, len(data.text))
    assert data.title
    if not config.get("use_author"):
        assert data.author is None
    if slug == "doxa":
        assert not data.text.startswith("Если вы находитесь")


def test_excerpt_is_cut_on_word_boundary():
    text = "\n\n".join(["Слово " * 100] * 5)
    ex = make_excerpt("Заголовок", text)
    assert ex.startswith("Заголовок\n\n") and len(ex) <= 1200 and ex.endswith("…")
    assert make_excerpt("Т", "А\n\nБ\n\nВ\n\nГ") == "Т\n\nА\n\nБ\n\nВ"  # 3 абзаца


async def test_links_over_per_run_limit_are_fetched_by_next_runs(db, raw_dir, monkeypatch):
    """Ведомости 22.12: 200 ссылок, лимит 60 — остальные 140 должны догрузиться, а не застрять."""
    seed(db)
    monkeypatch.setattr(get_settings(), "ingest_max_per_run", 2)
    base = "https://www.vedomosti.ru"
    urls = [f"{base}/politics/news/2026/12/22/{i}" for i in range(5)]
    feed = rss([(u, f"Заметка {i}", "Политика") for i, u in enumerate(urls)])
    routes = {f"{base}/rss/news": (200, feed)} | {u: (200, page("vedomosti")) for u in urls}

    loaded = [(await collect("vedomosti", FakeWeb(dict(routes)))).fetched_ok for _ in range(3)]
    assert loaded == [2, 2, 1]
    assert {a.status for a in (await articles("vedomosti")).values()} == {"extracted"}


def test_doxa_tooltips_do_not_glue_into_text():
    """DOXA 21.12: пояснение к термину склеивалось с текстом: «госизмене»«Госизмена» — статья…"""
    config = next(o for o in OUTLETS if o["slug"] == "doxa")["feeds"][0]["config"]
    data = extract(page("doxa-notes"), "https://doxa.team/news/x", config)
    assert "»«" not in data.text
    assert "статья 275 УК РФ" not in data.text
    assert "по делам о «госизмене», " in data.text  # сам термин на месте, текст после него — тоже
    assert len(data.text) > 2000


async def test_reextract_applies_new_rules_from_saved_html(db, raw_dir):
    """Собрали со старыми правилами → правила поменялись → переизвлекли без загрузки с сайта."""
    from app.ingest.collect import reextract_feed

    seed(db)
    feed = db.scalar(select(Feed).join(Outlet).where(Outlet.slug == "doxa"))
    rules = dict(feed.config)
    feed.config = {k: v for k, v in rules.items() if k != "remove_classes"}  # «старые» правила
    db.commit()
    url = "https://doxa.team/news/2026-12-21-gosizmena"
    web = FakeWeb(
        {
            "https://doxa.team/news": (200, '<a href="/news/2026-12-21-gosizmena">x</a>'),
            url: (200, page("doxa-notes")),
        }
    )
    await collect("doxa", web)
    assert "»«" in (await articles("doxa"))[url].full_text  # склейка есть

    feed.config = rules
    db.commit()
    async with SessionLocal() as s:
        assert await reextract_feed(s, feed.id) == {"updated": 1, "skipped": 0, "no_html": 0}
    a = (await articles("doxa"))[url]
    assert "»«" not in a.full_text and "»«" not in a.excerpt
