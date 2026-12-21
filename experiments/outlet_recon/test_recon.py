# /// script
# requires-python = ">=3.12"
# dependencies = ["httpx>=0.28", "feedparser>=6.0", "trafilatura>=2.0", "lxml>=5.0",
#                 "pytest>=8.3", "pytest-asyncio>=0.24"]
# ///
"""Офлайн-проверка разведки: подменённая сеть с пятью типичными сайтами.

Запуск: uv run --script experiments/outlet_recon/test_recon.py
"""

import sys
from pathlib import Path

import httpx
import pytest

sys.path.insert(0, str(Path(__file__).parent))
import recon  # noqa: E402

PARA = (
    "Власти города сообщили о новом решении по транспортной реформе, которое вступит "
    "в силу с первого числа следующего месяца и затронет тысячи жителей. "
)


def article_html(title: str, n_paras: int = 6, date: str = "2026-12-20") -> str:
    body = "".join(f"<p>{PARA}{i}</p>" for i in range(n_paras))
    return (
        f"<html><head><title>{title}</title>"
        f'<meta property="article:published_time" content="{date}T10:00:00+00:00">'
        f'<meta name="author" content="Иван Петров"></head>'
        f"<body><header>меню</header><article><h1>{title}</h1>{body}</article>"
        f"<footer>подвал</footer></body></html>"
    )


def rss(base: str, paths: list[str]) -> str:
    items = "".join(
        f"<item><title>Материал {i}</title><link>{base}{p}?utm_source=rss</link>"
        f"<pubDate>Sun, 20 Dec 2026 10:0{i % 10}:00 +0000</pubDate>"
        f"<description>Короткий анонс</description></item>"
        for i, p in enumerate(paths)
    )
    head = '<?xml version="1.0"?><rss version="2.0"><channel><title>t</title>'
    return f"{head}{items}</channel></rss>"


SPA = (
    '<html><head><title>x</title></head><body><div id="root"></div>'
    '<script id="__NEXT_DATA__">' + '{"a":1}' * 5000 + "</script></body></html>"
)


def handler(request: httpx.Request) -> httpx.Response:
    host, path = request.url.host, request.url.path
    base = f"https://{host}"
    if path == "/robots.txt":
        if host == "blocked.test":
            return httpx.Response(403)
        return httpx.Response(200, text="User-agent: *\nDisallow: /private/\n")
    # 1. Хорошее издание с RSS.
    if host == "rssok.test":
        if path == "/rss":
            return httpx.Response(200, text=rss(base, [f"/news/a{i}" for i in range(8)]))
        if path.startswith("/news/"):
            return httpx.Response(200, text=article_html(f"Новость {path}"))
        return httpx.Response(200, text="<html><body>главная</body></html>")
    # 2. Нет ленты и карты сайта, есть страница-список.
    if host == "listonly.test":
        if path == "/news":
            links = "".join(f'<a href="/news/2026-12-20-item-{i}">Пункт {i}</a>' for i in range(6))
            return httpx.Response(
                200, text=f"<html><body>{links}<a href='/about'>о нас</a></body></html>"
            )
        if path.startswith("/news/"):
            return httpx.Response(200, text=article_html(f"Список {path}"))
        if path == "/":
            return httpx.Response(200, text="<html><body>главная</body></html>")
        return httpx.Response(404)
    # 3. Всё закрыто.
    if host == "blocked.test":
        return httpx.Response(403)
    # 4. Лента есть, страницы — JS-приложение.
    if host == "jsapp.test":
        if path == "/rss":
            return httpx.Response(200, text=rss(base, [f"/p/{i}" for i in range(6)]))
        return httpx.Response(200, text=SPA)
    # 5. Лента со смесью видео и онлайн-трансляций.
    if host == "mixed.test":
        if path == "/rss":
            return httpx.Response(
                200, text=rss(base, ["/video/1", "/video/2", "/video/3", "/n/1", "/n/2"])
            )
        if path.startswith("/video/"):
            return httpx.Response(200, text=article_html("Видео дня", n_paras=1))
        if path.startswith("/n/"):
            return httpx.Response(200, text=article_html("Обычный материал"))
        return httpx.Response(200, text="<html></html>")
    # 6. Есть только карта сайта (индекс → вложенная).
    if host == "sitemap.test":
        if path == "/sitemap.xml":
            return httpx.Response(
                200,
                text=(
                    '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                    f"<sitemap><loc>{base}/sm-2026-11.xml</loc></sitemap>"
                    f"<sitemap><loc>{base}/sm-2026-12.xml</loc></sitemap></sitemapindex>"
                ),
            )
        if path == "/sm-2026-12.xml":
            urls = "".join(
                f"<url><loc>{base}/2026/12/{d:02d}/story</loc>"
                f"<lastmod>2026-12-{d:02d}</lastmod></url>"
                for d in range(1, 6)
            )
            return httpx.Response(
                200,
                text=(
                    f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>'
                ),
            )
        if path.startswith("/2026/"):
            return httpx.Response(200, text=article_html(f"Карта {path}"))
        if path == "/":
            return httpx.Response(200, text="<html></html>")
        return httpx.Response(404)
    return httpx.Response(404)


def outlet(slug: str, **kw) -> recon.Outlet:
    return recon.Outlet(slug, slug, f"https://{slug}.test/", **kw)


async def run(o: recon.Outlet, tmp_path: Path) -> recon.OutletResult:
    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        return await recon.recon_outlet(o, client, limit=20, samples_dir=tmp_path, delay=0)


@pytest.mark.asyncio
async def test_rss_outlet_is_good(tmp_path):
    r = await run(outlet("rssok", feeds=["https://rssok.test/rss"]), tmp_path)
    assert r.method == "rss" and r.links_found == 8
    assert r.verdict == "RSS, всё хорошо", r.verdict_reason
    assert r.stats["text_ge_300_pct"] == 100 and r.stats["date_pct"] == 100
    assert r.stats["author_pct"] == 100
    # метки utm_ отрезаны
    assert all("utm_" not in a.url for a in r.articles)
    assert len(list((tmp_path / "rssok").glob("*.html"))) == 3


@pytest.mark.asyncio
async def test_list_page_fallback(tmp_path):
    o = outlet(
        "listonly",
        feeds=["https://listonly.test/rss"],
        sitemaps=["https://listonly.test/sitemap.xml"],
        list_pages=["https://listonly.test/news"],
        article_pattern=r"/news/[^/]+$",
    )
    r = await run(o, tmp_path)
    assert r.method == "list" and r.links_found == 6
    assert r.verdict == "нужна страница-список", r.verdict_reason


@pytest.mark.asyncio
async def test_blocked_outlet(tmp_path):
    r = await run(outlet("blocked", feeds=["https://blocked.test/rss"]), tmp_path)
    assert r.verdict == "недоступно"


@pytest.mark.asyncio
async def test_js_outlet_needs_browser(tmp_path):
    r = await run(outlet("jsapp", feeds=["https://jsapp.test/rss"]), tmp_path)
    assert r.verdict == "нужен браузер", (r.verdict, r.stats)


@pytest.mark.asyncio
async def test_mixed_feed_suggests_exclusions(tmp_path):
    r = await run(outlet("mixed", feeds=["https://mixed.test/rss"]), tmp_path)
    assert "path:/video/" in r.exclusion_candidates
    assert r.exclusion_candidates["path:/video/"]["short_text"] == 3
    assert r.verdict == "нужны селекторы"


@pytest.mark.asyncio
async def test_sitemap_index_fallback(tmp_path):
    o = outlet("sitemap", sitemaps=["https://sitemap.test/sitemap.xml"])
    r = await run(o, tmp_path)
    assert r.method == "sitemap" and r.links_found == 5
    assert r.articles[0].url.endswith("/2026/12/05/story")  # самые свежие первыми
    assert r.verdict == "карта сайта, всё хорошо", (r.verdict, r.verdict_reason)


def test_report_renders(tmp_path):
    res = recon.OutletResult(
        "x", "X", verdict="RSS, всё хорошо", method="rss", stats={"http_ok_pct": 100}
    )
    text = recon.render_report([res], "now")
    assert "| X | **RSS, всё хорошо** |" in text


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q", "-p", "no:cacheprovider"]))
