# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "httpx>=0.28",
#     "feedparser>=6.0",
#     "trafilatura>=2.0",
#     "lxml>=5.0",
# ]
# ///
"""Разведка изданий для этапа 1 (задача 2).

Для каждого издания:
  1. читает robots.txt (разрешён ли сбор, какие карты сайта объявлены);
  2. ищет ленту: известные адреса RSS → автообнаружение на главной → карта сайта →
     страница-список;
  3. берёт до N последних ссылок, загружает страницы, извлекает текст trafilatura;
  4. считает заполненность полей и выносит вердикт;
  5. предлагает правила исключения (видео, подкасты, трансляции, дайджесты).

Запуск:  uv run experiments/outlet_recon/recon.py --out recon-out
Результат: recon-out/report.md, recon-out/results.json, recon-out/samples/<outlet>/*.html
"""

from __future__ import annotations

import argparse
import asyncio
import json
import re
import statistics
import time
from collections import Counter
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urljoin, urlparse, urlunparse
from urllib.robotparser import RobotFileParser

import feedparser
import httpx
import trafilatura
from lxml import etree, html

USER_AGENT = "NewsStoriesResearch/0.1 (research crawler; low volume)"
MIN_TEXT = 300  # символов: короче — считаем «пустым текстом»
DELAY = 1.0  # секунд между запросами к одному сайту

# Подозрительные участки адресов и заголовков — кандидаты в правила исключения.
SUSPECT_PATH = [
    "video",
    "podcast",
    "podcasts",
    "live",
    "online",
    "gallery",
    "photo",
    "games",
    "game",
    "quiz",
    "tests",
    "articles",
    "guides",
    "themes",
    "shapito",
    "razbor",
    "special",
    "promo",
    "partner",
    "afisha",
    "sport",
]
SUSPECT_TITLE = [
    r"\bонлайн\b",
    r"главное за",
    r"главное к",
    r"новости дня",
    r"выпуск",
    r"\bподкаст",
    r"\bвидео\b",
    r"прямой эфир",
    r"трансляци",
    r"дайджест",
]


@dataclass
class Outlet:
    slug: str
    name: str
    homepage: str
    feeds: list[str] = field(default_factory=list)  # известные кандидаты RSS/Atom
    sitemaps: list[str] = field(default_factory=list)  # кандидаты карт сайта
    list_pages: list[str] = field(default_factory=list)  # страницы-списки
    article_pattern: str = ""  # regex для ссылок на материалы на страницах-списках


def _month_sitemap() -> str:
    now = datetime.now(UTC)
    return f"https://ru.euronews.com/sitemaps/ru/articles-{now.year}-{now.month}.xml"


OUTLETS = [
    Outlet(
        "meduza",
        "Медуза",
        "https://meduza.io/",
        feeds=[
            "https://meduza.io/rss/all",
            "https://meduza.io/rss2/all",
            "https://meduza.io/rss/news",
        ],
    ),
    Outlet(
        "tvrain",
        "Дождь",
        "https://tvrain.tv/",
        feeds=[
            "https://tvrain.tv/export/rss/all.xml",
            "https://tvrain.tv/export/rss/news.xml",
            "https://tvrain.ru/export/rss/all.xml",
        ],
        list_pages=["https://tvrain.tv/news/"],
        article_pattern=r"/news/[^/?#]+-\d+/?$",
    ),
    Outlet(
        "euronews",
        "Euronews (ru)",
        "https://ru.euronews.com/",
        feeds=["https://ru.euronews.com/rss", "https://ru.euronews.com/rss?format=mrss"],
        sitemaps=[_month_sitemap(), "https://ru.euronews.com/sitemaps/ru/latest-news.xml"],
    ),
    Outlet(
        "svtv",
        "SVTV",
        "https://svtv.org/",
        feeds=[
            "https://svtv.org/rss",
            "https://svtv.org/feed",
            "https://svtv.org/rss.xml",
            "https://svtv.org/feed.xml",
        ],
        sitemaps=["https://svtv.org/sitemap.xml"],
        list_pages=["https://svtv.org/", "https://svtv.org/news"],
        article_pattern=r"svtv\.org/[a-z0-9-]+/[^/?#]{8,}/?$",
    ),
    Outlet(
        "fontanka",
        "Фонтанка",
        "https://www.fontanka.ru/",
        feeds=[
            "https://www.fontanka.ru/fontanka.rss",
            "https://www.fontanka.ru/rss-feeds/rss.xml",
            "https://www.fontanka.ru/rss.xml",
        ],
        sitemaps=["https://www.fontanka.ru/sitemap.xml"],
        list_pages=["https://www.fontanka.ru/24hours.html"],
        article_pattern=r"/\d{4}/\d{2}/\d{2}/\d+/?$",
    ),
    Outlet(
        "doxa",
        "DOXA",
        "https://doxa.team/",
        feeds=[
            "https://doxa.team/rss",
            "https://doxa.team/feed",
            "https://doxa.team/rss.xml",
            "https://doxa.team/feed.xml",
        ],
        sitemaps=["https://doxa.team/sitemap.xml"],
        list_pages=["https://doxa.team/news", "https://doxa.team/"],
        article_pattern=r"/(news|articles)/[^/?#]+/?$",
    ),
]


# ---------------------------------------------------------------- модели результата
@dataclass
class Link:
    url: str
    title: str = ""
    published: str = ""  # из ленты/карты сайта
    feed_text_len: int = 0  # длина текста прямо в ленте (анонс или полный текст)


@dataclass
class ArticleCheck:
    url: str
    status: int | str
    title: str = ""
    text_len: int = 0
    date: str = ""
    author: str = ""
    html_len: int = 0
    feed_date: str = ""
    feed_text_len: int = 0
    suspect: list[str] = field(default_factory=list)
    looks_js: bool = False
    error: str = ""


@dataclass
class OutletResult:
    slug: str
    name: str
    robots: dict = field(default_factory=dict)
    homepage_status: int | str = ""
    discovery: list[dict] = field(default_factory=list)  # всё, что пробовали
    method: str = ""  # rss | sitemap | list | none
    method_url: str = ""
    links_found: int = 0
    articles: list[ArticleCheck] = field(default_factory=list)
    stats: dict = field(default_factory=dict)
    verdict: str = ""
    verdict_reason: str = ""
    exclusion_candidates: dict = field(default_factory=dict)


# ---------------------------------------------------------------- сеть
class Fetcher:
    """HTTP-клиент с паузой между запросами к одному хосту и учётом robots.txt."""

    def __init__(self, client: httpx.AsyncClient, delay: float = DELAY):
        self.client = client
        self.delay = delay
        self._last: dict[str, float] = {}
        self.robots: dict[str, RobotFileParser | None] = {}

    async def get(self, url: str) -> httpx.Response | Exception:
        host = urlparse(url).netloc
        wait = self._last.get(host, 0) + self.delay - time.monotonic()
        if wait > 0:
            await asyncio.sleep(wait)
        self._last[host] = time.monotonic()
        try:
            return await self.client.get(url)
        except Exception as exc:  # сеть, TLS, таймаут
            return exc

    async def load_robots(self, homepage: str) -> dict:
        root = "{0.scheme}://{0.netloc}".format(urlparse(homepage))
        resp = await self.get(root + "/robots.txt")
        info: dict = {"url": root + "/robots.txt"}
        if isinstance(resp, Exception):
            info["status"] = f"error: {type(resp).__name__}"
            self.robots[urlparse(homepage).netloc] = None
            return info
        info["status"] = resp.status_code
        if resp.status_code != 200:
            self.robots[urlparse(homepage).netloc] = None
            return info
        rp = RobotFileParser()
        rp.parse(resp.text.splitlines())
        self.robots[urlparse(homepage).netloc] = rp
        info["sitemaps"] = rp.site_maps() or []
        info["allows_homepage"] = rp.can_fetch(USER_AGENT, homepage)
        return info

    def allowed(self, url: str) -> bool:
        rp = self.robots.get(urlparse(url).netloc)
        return True if rp is None else rp.can_fetch(USER_AGENT, url)


def canonical(url: str) -> str:
    """Ссылка без меток отслеживания и якоря."""
    p = urlparse(url)
    query = "&".join(
        kv
        for kv in p.query.split("&")
        if kv and not kv.split("=")[0].lower().startswith(("utm_", "fbclid", "gclid", "yclid"))
    )
    return urlunparse((p.scheme, p.netloc.lower(), p.path, "", query, ""))


# ---------------------------------------------------------------- обнаружение ссылок
def parse_feed(body: bytes) -> list[Link]:
    parsed = feedparser.parse(body)
    links = []
    for e in parsed.entries:
        url = e.get("link") or ""
        if not url:
            continue
        content = ""
        if e.get("content"):
            content = " ".join(c.get("value", "") for c in e["content"])
        elif e.get("summary"):
            content = e["summary"]
        text = re.sub(r"<[^>]+>", " ", content)
        links.append(
            Link(
                canonical(url),
                e.get("title", "").strip(),
                e.get("published", "") or e.get("updated", ""),
                len(text.strip()),
            )
        )
    return links


def parse_sitemap(body: bytes) -> tuple[list[Link], list[str]]:
    """Возвращает (ссылки на страницы, вложенные карты сайта)."""
    try:
        root = etree.fromstring(body, parser=etree.XMLParser(recover=True, huge_tree=True))
    except etree.XMLSyntaxError:
        return [], []
    if root is None:
        return [], []
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    nested = [
        loc.text.strip() for loc in root.xpath("//s:sitemap/s:loc", namespaces=ns) if loc.text
    ]
    links = []
    for u in root.xpath("//s:url", namespaces=ns):
        loc = u.findtext("s:loc", namespaces=ns)
        if not loc:
            continue
        lastmod = u.findtext("s:lastmod", namespaces=ns) or ""
        title = u.xpath("string(.//*[local-name()='title'])").strip()
        pub = u.xpath("string(.//*[local-name()='publication_date'])").strip()
        links.append(Link(canonical(loc.strip()), title, pub or lastmod))
    links.sort(key=lambda link: link.published, reverse=True)
    return links, nested


def discover_feed_links(page_html: str, base: str) -> list[str]:
    try:
        doc = html.fromstring(page_html)
    except (etree.ParserError, ValueError):
        return []
    out = []
    for el in doc.xpath("//link[@rel='alternate']"):
        t = (el.get("type") or "").lower()
        if "rss" in t or "atom" in t:
            out.append(urljoin(base, el.get("href", "")))
    return out


def links_from_list_page(page_html: str, base: str, pattern: str) -> list[Link]:
    try:
        doc = html.fromstring(page_html)
    except (etree.ParserError, ValueError):
        return []
    rx = re.compile(pattern)
    host = urlparse(base).netloc.removeprefix("www.")
    seen, out = set(), []
    for a in doc.xpath("//a[@href]"):
        url = canonical(urljoin(base, a.get("href")))
        if urlparse(url).netloc.removeprefix("www.") != host or not rx.search(url):
            continue
        if url in seen:
            continue
        seen.add(url)
        out.append(Link(url, " ".join(a.text_content().split())[:200]))
    return out


async def discover(outlet: Outlet, f: Fetcher, res: OutletResult) -> list[Link]:
    # 1. Известные адреса лент.
    hp = await f.get(outlet.homepage)
    hp_html = ""
    if isinstance(hp, Exception):
        res.homepage_status = f"error: {type(hp).__name__}: {str(hp)[:120]}"
    else:
        res.homepage_status = hp.status_code
        hp_html = hp.text if hp.status_code == 200 else ""
    candidates = list(outlet.feeds) + [
        u for u in discover_feed_links(hp_html, outlet.homepage) if u not in outlet.feeds
    ]

    best: tuple[str, list[Link]] | None = None
    for url in candidates:
        r = await f.get(url)
        if isinstance(r, Exception):
            res.discovery.append({"kind": "rss", "url": url, "result": type(r).__name__})
            continue
        items = parse_feed(r.content) if r.status_code == 200 else []
        res.discovery.append(
            {"kind": "rss", "url": url, "result": r.status_code, "items": len(items)}
        )
        if items and (best is None or len(items) > len(best[1])):
            best = (url, items)
    if best:
        res.method, res.method_url = "rss", best[0]
        return best[1]

    # 2. Карты сайта: заданные + из robots.txt. Берём самую свежую.
    sitemaps = list(outlet.sitemaps) + [
        s for s in res.robots.get("sitemaps", []) if s not in outlet.sitemaps
    ]
    for url in sitemaps[:6]:
        r = await f.get(url)
        if isinstance(r, Exception) or r.status_code != 200:
            res.discovery.append(
                {
                    "kind": "sitemap",
                    "url": url,
                    "result": type(r).__name__ if isinstance(r, Exception) else r.status_code,
                }
            )
            continue
        links, nested = parse_sitemap(r.content)
        res.discovery.append(
            {
                "kind": "sitemap",
                "url": url,
                "result": 200,
                "items": len(links),
                "nested": len(nested),
            }
        )
        if not links and nested:
            # Индекс карт: пробуем самые свежие вложенные (по имени обычно видно дату).
            for sub in sorted(nested, reverse=True)[:3]:
                r2 = await f.get(sub)
                if isinstance(r2, Exception) or r2.status_code != 200:
                    continue
                links, _ = parse_sitemap(r2.content)
                res.discovery.append(
                    {"kind": "sitemap", "url": sub, "result": 200, "items": len(links)}
                )
                if links:
                    url = sub
                    break
        if outlet.article_pattern:
            rx = re.compile(outlet.article_pattern)
            links = [link for link in links if rx.search(link.url)] or links
        if links:
            res.method, res.method_url = "sitemap", url
            return links

    # 3. Страница-список.
    for url in outlet.list_pages:
        r = await f.get(url)
        if isinstance(r, Exception) or r.status_code != 200:
            res.discovery.append(
                {
                    "kind": "list",
                    "url": url,
                    "result": type(r).__name__ if isinstance(r, Exception) else r.status_code,
                }
            )
            continue
        links = links_from_list_page(r.text, url, outlet.article_pattern or r".")
        res.discovery.append({"kind": "list", "url": url, "result": 200, "items": len(links)})
        if links:
            res.method, res.method_url = "list", url
            return links

    res.method = "none"
    return []


# ---------------------------------------------------------------- проверка материалов
def suspects(url: str, title: str) -> list[str]:
    found = []
    segs = [s.lower() for s in urlparse(url).path.split("/") if s]
    for s in SUSPECT_PATH:
        if s in segs:
            found.append(f"path:/{s}/")
    for pat in SUSPECT_TITLE:
        if re.search(pat, title.lower()):
            found.append(f"title:{pat}")
    return found


def looks_js_rendered(page_html: str, text_len: int) -> bool:
    """Текста мало, а страница большая и похожа на одностраничное приложение."""
    markers = (
        "__NEXT_DATA__",
        "window.__NUXT__",
        'id="root"></div>',
        'id="app"></div>',
        "__INITIAL_STATE__",
    )
    return text_len < MIN_TEXT and len(page_html) > 20_000 and any(m in page_html for m in markers)


async def check_article(link: Link, f: Fetcher, samples: Path | None) -> ArticleCheck:
    chk = ArticleCheck(link.url, "", feed_date=link.published, feed_text_len=link.feed_text_len)
    chk.suspect = suspects(link.url, link.title)
    if not f.allowed(link.url):
        chk.status = "robots-disallow"
        return chk
    r = await f.get(link.url)
    if isinstance(r, Exception):
        chk.status, chk.error = "error", f"{type(r).__name__}: {str(r)[:120]}"
        return chk
    chk.status = r.status_code
    if r.status_code != 200:
        return chk
    page = r.text
    chk.html_len = len(page)
    doc = trafilatura.bare_extraction(
        page, url=link.url, with_metadata=True, include_comments=False, favor_precision=True
    )
    if doc is not None:
        d = doc if isinstance(doc, dict) else doc.as_dict()
        chk.title = (d.get("title") or link.title or "").strip()
        chk.text_len = len((d.get("text") or "").strip())
        chk.date = d.get("date") or ""
        chk.author = d.get("author") or ""
    else:
        chk.title = link.title
    if not chk.suspect and chk.title:
        chk.suspect = suspects(link.url, chk.title)
    chk.looks_js = looks_js_rendered(page, chk.text_len)
    if samples is not None:
        samples.mkdir(parents=True, exist_ok=True)
        n = len(list(samples.glob("*.html")))
        if n < 3:
            (samples / f"{n + 1}.html").write_text(page, encoding="utf-8")
    return chk


def pct(n: int, d: int) -> float:
    return round(100 * n / d, 1) if d else 0.0


def summarize(res: OutletResult) -> None:
    ok = [a for a in res.articles if a.status == 200]
    total = len(res.articles)
    good_text = [a for a in ok if a.text_len >= MIN_TEXT]
    with_date = [a for a in ok if a.date or a.feed_date]
    lens = [a.text_len for a in ok if a.text_len]
    res.stats = {
        "checked": total,
        "http_ok": len(ok),
        "http_ok_pct": pct(len(ok), total),
        "text_ge_300_pct": pct(len(good_text), len(ok)),
        "date_pct": pct(len(with_date), len(ok)),
        "date_from_page_pct": pct(sum(1 for a in ok if a.date), len(ok)),
        "author_pct": pct(sum(1 for a in ok if a.author), len(ok)),
        "median_text_len": int(statistics.median(lens)) if lens else 0,
        "feed_full_text_pct": pct(sum(1 for a in res.articles if a.feed_text_len >= 1500), total),
        "js_suspect": sum(1 for a in ok if a.looks_js),
        "statuses": dict(Counter(str(a.status) for a in res.articles)),
    }
    # Правила исключения: что встречается среди адресов/заголовков.
    cnt = Counter(s for a in res.articles for s in a.suspect)
    short = Counter(s for a in ok if a.text_len < MIN_TEXT for s in a.suspect)
    res.exclusion_candidates = {
        k: {"seen": v, "short_text": short.get(k, 0)} for k, v in cnt.most_common()
    }

    s = res.stats
    blocked = res.homepage_status != 200 and res.method == "none"
    if blocked or (total and s["http_ok_pct"] < 50):
        res.verdict = "недоступно"
        res.verdict_reason = f"главная: {res.homepage_status}; статусы материалов: {s['statuses']}"
    elif res.method == "none":
        res.verdict = "лента не найдена"
        res.verdict_reason = (
            "не найдено ни ленты, ни карты сайта, ни списка по шаблону — "
            "нужно вручную найти страницу-список и задать шаблон ссылок"
        )
    elif s["js_suspect"] >= max(3, len(ok) // 3):
        res.verdict = "нужен браузер"
        res.verdict_reason = (
            f"у {s['js_suspect']} из {len(ok)} страниц текст не "
            "извлекается, а разметка похожа на JS-приложение"
        )
    elif s["text_ge_300_pct"] < 80 or s["date_pct"] < 80:
        res.verdict = "нужны селекторы"
        res.verdict_reason = (
            f"текст ≥{MIN_TEXT} у {s['text_ge_300_pct']}%, дата у "
            f"{s['date_pct']}% — общий извлекатель справляется плохо "
            "(или в выборке много видео/коротких материалов, см. правила "
            "исключения)"
        )
    elif res.method == "rss":
        res.verdict = "RSS, всё хорошо"
        res.verdict_reason = f"лента {res.method_url}"
    else:
        res.verdict = (
            "карта сайта, всё хорошо" if res.method == "sitemap" else "нужна страница-список"
        )
        res.verdict_reason = f"{res.method}: {res.method_url}"


async def recon_outlet(
    outlet: Outlet,
    client: httpx.AsyncClient,
    limit: int,
    samples_dir: Path | None,
    delay: float = DELAY,
) -> OutletResult:
    f = Fetcher(client, delay)
    res = OutletResult(outlet.slug, outlet.name)
    res.robots = await f.load_robots(outlet.homepage)
    links = await discover(outlet, f, res)
    res.links_found = len(links)
    sd = samples_dir / outlet.slug if samples_dir else None
    for link in links[:limit]:
        res.articles.append(await check_article(link, f, sd))
    summarize(res)
    return res


# ---------------------------------------------------------------- отчёт
def render_report(results: list[OutletResult], started: str) -> str:
    out = [
        f"# Разведка изданий — сырой отчёт\n\n*Прогон {started}. "
        f"User-Agent: `{USER_AGENT}`. Порог текста: {MIN_TEXT} символов.*\n",
        "| Издание | Вердикт | Способ | Ссылок | HTTP 200 | Текст ≥300 | Дата | Автор "
        "| Медиана текста | Полный текст в ленте |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in results:
        s = r.stats
        out.append(
            f"| {r.name} | **{r.verdict}** | {r.method} | {r.links_found} | "
            f"{s.get('http_ok_pct', 0)}% | {s.get('text_ge_300_pct', 0)}% | "
            f"{s.get('date_pct', 0)}% | {s.get('author_pct', 0)}% | "
            f"{s.get('median_text_len', 0)} | {s.get('feed_full_text_pct', 0)}% |"
        )
    for r in results:
        out.append(f"\n## {r.name} (`{r.slug}`)\n")
        out.append(f"- **Вердикт:** {r.verdict} — {r.verdict_reason}")
        out.append(
            f"- **Главная:** {r.homepage_status}; **robots.txt:** "
            f"{r.robots.get('status')}, карты сайта: {r.robots.get('sitemaps', [])}"
        )
        out.append(f"- **Способ сбора:** {r.method} {r.method_url}")
        out.append("- **Что пробовали:**")
        for d in r.discovery:
            extra = f", элементов: {d['items']}" if "items" in d else ""
            out.append(f"  - {d['kind']} `{d['url']}` → {d['result']}{extra}")
        if r.exclusion_candidates:
            out.append(
                "- **Кандидаты в правила исключения** (встречено / из них с коротким текстом):"
            )
            for k, v in r.exclusion_candidates.items():
                out.append(f"  - `{k}`: {v['seen']} / {v['short_text']}")
        if r.articles:
            out.append("\n| # | Статус | Текст | Дата (стр.) | Дата (лента) | Автор | Заголовок |")
            out.append("|---|---|---|---|---|---|---|")
            for i, a in enumerate(r.articles, 1):
                title = (a.title or "").replace("|", "/")[:70]
                flag = " ⚠JS" if a.looks_js else ""
                out.append(
                    f"| {i} | {a.status}{flag} | {a.text_len} | {a.date} | "
                    f"{a.feed_date[:25]} | {(a.author or '')[:25]} | "
                    f"[{title or a.url}]({a.url}) |"
                )
    return "\n".join(out) + "\n"


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="recon-out")
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--only", nargs="*", help="slug изданий")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    started = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    outlets = [o for o in OUTLETS if not args.only or o.slug in args.only]
    async with httpx.AsyncClient(
        headers={"User-Agent": USER_AGENT}, timeout=20, follow_redirects=True
    ) as client:
        results = await asyncio.gather(
            *(recon_outlet(o, client, args.limit, out / "samples") for o in outlets)
        )
    (out / "results.json").write_text(
        json.dumps([asdict(r) for r in results], ensure_ascii=False, indent=1), encoding="utf-8"
    )
    (out / "report.md").write_text(render_report(results, started), encoding="utf-8")
    for r in results:
        print(f"{r.slug:10} {r.verdict:25} {r.method:8} {r.stats}")


if __name__ == "__main__":
    asyncio.run(main())
