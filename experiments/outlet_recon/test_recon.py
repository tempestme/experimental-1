# /// script
# requires-python = ">=3.12"
# dependencies = ["httpx>=0.28", "feedparser>=6.0", "trafilatura>=2.0", "lxml>=5.0",
#                 "pytest>=8.3", "pytest-asyncio>=0.24"]
# ///
"""Офлайн-проверка разведки: подменённая сеть с типичными сайтами.

Запуск: uv run --script experiments/outlet_recon/test_recon.py
"""

import sys
from datetime import date
from pathlib import Path

import httpx
import pytest

sys.path.insert(0, str(Path(__file__).parent))
import recon

TODAY = date(2026, 12, 21)
PARA = (
    "Власти города сообщили о новом решении по транспортной реформе, которое вступит "
    "в силу с первого числа следующего месяца и затронет тысячи жителей. "
)


def article_html(title: str, n_paras: int = 6, day: str = "2026-12-20") -> str:
    body = "".join(f"<p>{PARA}{i}</p>" for i in range(n_paras))
    return (
        f"<html><head><title>{title}</title>"
        f'<meta property="article:published_time" content="{day}T10:00:00+00:00">'
        f'<meta name="author" content="Автор {len(title) % 3}"></head>'
        f"<body><header>меню</header><article><h1>{title}</h1>{body}</article>"
        f"<footer>подвал</footer></body></html>"
    )


def rss(base: str, paths: list[str], pub: str = "Sun, 20 Dec 2026 10:00:00 +0000") -> str:
    items = "".join(
        f"<item><title>Материал {i}</title><link>{base}{p}?utm_source=rss&amp;from=rss</link>"
        f"<pubDate>{pub}</pubDate><category>Рубрика {i % 2}</category>"
        f"<description>Короткий анонс</description></item>"
        for i, p in enumerate(paths)
    )
    head = '<?xml version="1.0"?><rss version="2.0"><channel><title>t</title>'
    return f"{head}{items}</channel></rss>"


def homepage(paths: list[str]) -> str:
    links = "".join(f'<a href="{p}">ссылка</a>' for p in paths)
    return f"<html><body>{links}<a href='/about'>о нас</a></body></html>"


SPA = (
    '<html><head><title>x</title></head><body><div id="root"></div>'
    '<script id="__NEXT_DATA__">' + '{"a":1}' * 5000 + "</script></body></html>"
)
FRESH = [f"/news/2026-12-20-item-{i}" for i in range(6)]


def urlset(items: str) -> str:
    return f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{items}</urlset>'


def handler(request: httpx.Request) -> httpx.Response:
    host, path = request.url.host, request.url.path
    base = f"https://{host}"
    if path == "/robots.txt":
        if host == "blocked.test":
            return httpx.Response(403)
        return httpx.Response(200, text="User-agent: *\nDisallow: /private/\n")
    if host == "blocked.test":
        return httpx.Response(403)
    # Общие страницы материалов.
    if path.startswith(("/news/", "/n/", "/2026/")):
        return httpx.Response(200, text=article_html(f"Материал {path}"))
    if path.startswith("/video/"):
        return httpx.Response(200, text=article_html("Видео дня", n_paras=1))
    # 1. Хорошее издание с RSS.
    if host == "rssok.test":
        if path == "/rss":
            return httpx.Response(200, text=rss(base, FRESH))
        return httpx.Response(200, text=homepage(FRESH[:4]))
    # 2. Нет ленты и карты сайта, ссылки только на главной.
    if host == "listonly.test":
        if path == "/":
            return httpx.Response(200, text=homepage(FRESH))
        return httpx.Response(404)
    # 3. Лента есть, страницы — JS-приложение.
    if host == "jsapp.test":
        if path == "/rss":
            return httpx.Response(200, text=rss(base, [f"/p/{i}" for i in range(6)]))
        return httpx.Response(200, text=SPA)
    # 4. Лента со смесью видео и обычных материалов.
    if host == "mixed.test":
        if path == "/rss":
            paths = ["/video/1", "/video/2", "/video/3", "/n/1", "/n/2"]
            return httpx.Response(200, text=rss(base, paths))
        return httpx.Response(200, text="<html></html>")
    # 5. Есть только карта сайта (индекс → вложенная).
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
            items = "".join(
                f"<url><loc>{base}/2026/12/{d:02d}/story</loc>"
                f"<lastmod>2026-12-{d:02d}</lastmod></url>"
                for d in range(15, 21)
            )
            return httpx.Response(200, text=urlset(items))
        if path == "/":
            return httpx.Response(200, text="<html></html>")
        return httpx.Response(404)
    # 6. Лента застряла (русские даты, месяц назад), на главной свежие материалы.
    if host == "stale.test":
        if path == "/feed/rss/":
            old = [f"/news/2026-11-10-old-{i}" for i in range(5)]
            return httpx.Response(200, text=rss(base, old, pub="Вт, 10 Ноя 2026 12:00:00"))
        if path == "/":
            return httpx.Response(200, text=homepage(FRESH))
        return httpx.Response(404)
    # 7. Карта сайта только из служебных страниц, материалы — на главной.
    if host == "junksitemap.test":
        if path == "/sitemap.xml":
            items = "".join(
                f"<url><loc>{base}/{p}</loc><lastmod>2026-12-20</lastmod></url>"
                for p in ("about", "act", "pride")
            )
            return httpx.Response(200, text=urlset(items))
        if path == "/":
            return httpx.Response(200, text=homepage(FRESH))
        return httpx.Response(200, text=SPA)
    # 8. Издание перестало публиковаться: и лента, и главная — месячной давности.
    if host == "dead.test":
        old = [f"/news/2026-11-10-old-{i}" for i in range(5)]
        if path == "/feed":
            return httpx.Response(200, text=rss(base, old, pub="Вт, 10 Ноя 2026 12:00:00"))
        return httpx.Response(200, text=homepage(old))
    # 9. В начале каждого текста одинаковая служебная плашка; в списке закреплён старый материал.
    if host == "banner.test":
        if path == "/":
            pinned = ["/b/2025-09-30-pinned", *[f"/b/2026-12-{d}-fresh" for d in (18, 19, 20)]]
            return httpx.Response(200, text=homepage(pinned))
        if path.startswith("/b/"):
            banner = (
                "<p>Если вы находитесь в России, вам нельзя репостить этот материал "
                "без пометки, это служебное предупреждение редакции.</p>"
            )
            body = article_html(f"Материал {path}").replace("<h1>", banner + "<h1>", 1)
            body = body.replace("<h1>", "<div>", 1).replace("</h1>", "</div>", 1)
            return httpx.Response(200, text=body)
    return httpx.Response(404)


NEWS = r"/(news|n|video|p|2026)/"


def outlet(slug: str, **kw) -> recon.Outlet:
    return recon.Outlet(slug, slug, f"https://{slug}.test/", kw.pop("pattern", NEWS), **kw)


async def run(o: recon.Outlet, tmp_path: Path) -> recon.OutletResult:
    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        return await recon.recon_outlet(
            o, client, limit=20, samples_dir=tmp_path, delay=0, today=TODAY
        )


async def test_rss_outlet_is_good(tmp_path):
    r = await run(outlet("rssok", feeds=["https://rssok.test/rss"]), tmp_path)
    assert r.method == "rss" and r.links_found == 6
    assert r.verdict == "RSS, всё хорошо", r.verdict_reason
    assert r.stats["text_ge_300_pct"] == 100 and r.stats["date_pct"] == 100
    assert r.newest == "2026-12-20"
    assert r.homepage_in_method_pct == 100
    assert all("utm_" not in a.url and "from=" not in a.url for a in r.articles)
    assert r.top_categories == {"Рубрика 0": 3, "Рубрика 1": 3}
    assert len(list((tmp_path / "rssok").glob("*.html"))) == 3
    assert "Власти города" in r.articles[0].text_head, r.articles[0].text_head


async def test_homepage_list_fallback(tmp_path):
    o = outlet(
        "listonly",
        feeds=["https://listonly.test/rss"],
        sitemaps=["https://listonly.test/sitemap.xml"],
    )
    r = await run(o, tmp_path)
    assert r.method == "list" and r.method_url == "https://listonly.test/"
    assert r.links_found == 6
    assert r.verdict == "нужна страница-список", r.verdict_reason


async def test_blocked_outlet(tmp_path):
    r = await run(outlet("blocked", feeds=["https://blocked.test/rss"]), tmp_path)
    assert r.verdict == "недоступно"


async def test_js_outlet_needs_browser(tmp_path):
    r = await run(outlet("jsapp", feeds=["https://jsapp.test/rss"]), tmp_path)
    assert r.verdict == "нужен браузер", (r.verdict, r.stats)


async def test_mixed_feed_suggests_exclusions(tmp_path):
    r = await run(outlet("mixed", feeds=["https://mixed.test/rss"]), tmp_path)
    assert r.exclusion_candidates["path:/video/"] == {"seen": 3, "short_text": 3}
    assert r.verdict == "нужны селекторы"


async def test_sitemap_index_fallback(tmp_path):
    r = await run(outlet("sitemap", sitemaps=["https://sitemap.test/sitemap.xml"]), tmp_path)
    assert r.method == "sitemap" and r.links_found == 6
    assert r.articles[0].url.endswith("/2026/12/20/story")  # самые свежие первыми
    assert r.verdict == "карта сайта, всё хорошо", (r.verdict, r.verdict_reason)


async def test_stale_feed_is_rejected_for_homepage(tmp_path):
    r = await run(outlet("stale", feeds=["https://stale.test/feed/rss/"]), tmp_path)
    assert r.rejected_feed["newest"] == "2026-11-10"  # русская дата разобрана
    assert r.method == "list" and r.newest == "2026-12-20"
    assert r.verdict == "нужна страница-список"
    assert any("застряла" in w for w in r.warnings)


async def test_sitemap_without_articles_is_skipped(tmp_path):
    o = outlet("junksitemap", sitemaps=["https://junksitemap.test/sitemap.xml"])
    r = await run(o, tmp_path)
    assert r.method == "list", r.discovery
    assert r.verdict == "нужна страница-список"
    assert all("/news/" in a.url for a in r.articles)


async def test_inactive_outlet(tmp_path):
    r = await run(outlet("dead", feeds=["https://dead.test/feed"]), tmp_path)
    assert r.method == "rss" and not r.rejected_feed
    assert r.verdict == "издание не обновляется", (r.verdict, r.verdict_reason)


async def test_boilerplate_and_pinned_items(tmp_path):
    r = await run(outlet("banner", pattern=r"/b/"), tmp_path)
    assert r.method == "list"
    assert r.articles[0].url.endswith("2026-12-20-fresh")  # закреплённый старый — в конце
    assert r.articles[-1].url.endswith("2025-09-30-pinned")
    assert r.verdict == "нужны селекторы", (r.verdict, r.warnings)
    assert r.stats["repeated_text_start"]["articles"] == 4


def test_paywall_marker_detected():
    assert recon.PAYWALL_RX.search("Чтобы продолжить чтение, оформите подписку")
    assert recon.PAYWALL_RX.search('"isAccessibleForFree": false')
    assert not recon.PAYWALL_RX.search("Обычный текст материала про подписание договора")


def test_parse_day_formats():
    assert recon.parse_day("Sun, 20 Dec 2026 10:00:00 +0000") == "2026-12-20"
    assert recon.parse_day("Вт, 10 Ноя 2026 12:00:00") == "2026-11-10"
    assert recon.parse_day("2026-12-01T10:00:00+03:00") == "2026-12-01"
    assert recon.parse_day("https://x.ru/2026/12/05/1") == "2026-12-05"
    assert recon.parse_day("нет даты") == ""
    # id в адресе Дождя не должен читаться как дата
    assert recon.parse_day("https://tvrain.tv/teleshow/x/news-201226-18-579707") == ""
    assert recon.parse_day("https://x.ru/news/2026-13-45-slug") == ""


def test_canonical_strips_tracking():
    url = "https://WWW.X.ru/a/?utm_source=r&from=rss&id=5#top"
    assert recon.canonical(url) == "https://x.ru/a?id=5"


def test_report_renders():
    res = recon.OutletResult(
        "x", "X", verdict="RSS, всё хорошо", method="rss", stats={"http_ok_pct": 100}
    )
    assert "| X | **RSS, всё хорошо** |" in recon.render_report([res], "now")


if __name__ == "__main__":
    args = [__file__, "-q", "-p", "no:cacheprovider", "-o", "asyncio_mode=auto"]
    raise SystemExit(pytest.main(args))
