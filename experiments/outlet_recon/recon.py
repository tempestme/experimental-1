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
  2. собирает ссылки на материалы с главной — эталон «что сейчас свежего»;
  3. ищет ленту: известные адреса RSS → автообнаружение на главной; проверяет, что лента
     свежая и содержит материалы с главной. Если ленты нет или она устарела —
     карта сайта → страница-список (в том числе главная);
  4. берёт до N последних ссылок, загружает страницы, извлекает текст trafilatura;
  5. считает заполненность полей и выносит вердикт;
  6. предлагает правила исключения (видео, передачи, подкасты, трансляции, дайджесты,
     рубрики ленты).

Запуск:  uv run experiments/outlet_recon/recon.py --out recon-out
Результат: recon-out/report.md, recon-out/results.json, recon-out/samples/<outlet>/*.html
"""

from __future__ import annotations

import argparse
import asyncio
import json
import re
import statistics
import sys
import time
import traceback
from collections import Counter
from dataclasses import asdict, dataclass, field
from datetime import UTC, date, datetime
from email.utils import parsedate_to_datetime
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
STALE_DAYS = 3  # лента, где самый свежий материал старше, считается застрявшей
FRESH_DAYS = 2  # «свежие» ссылки с главной — не старше этого
TRACKING_PARAMS = ("utm_", "fbclid", "gclid", "yclid", "from", "ref", "rss")

# Подозрительные участки адресов и заголовков — кандидаты в правила исключения.
SUSPECT_PATH = [
    "video",
    "videos",
    "teleshow",
    "shows",
    "programs",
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
    r"какой сегодня праздник",
    r"гороскоп",
]

# Признаки платного доступа: в конце текста или в разметке страницы.
PAYWALL_RX = re.compile(
    r"оформите подписку|чтобы продолжить чтение|доступно (только )?подписчикам|"
    r"полный текст доступен|paywall|isAccessibleForFree\"?\s*:\s*\"?false",
    re.IGNORECASE,
)

RU_MONTHS = {
    "янв": 1, "фев": 2, "мар": 3, "апр": 4, "мая": 5, "май": 5, "июн": 6,
    "июл": 7, "авг": 8, "сен": 9, "окт": 10, "ноя": 11, "дек": 12,
}  # fmt: skip


@dataclass
class Outlet:
    slug: str
    name: str
    homepage: str
    article_pattern: str  # regex по полной ссылке: что считается материалом
    feeds: list[str] = field(default_factory=list)  # известные кандидаты RSS/Atom
    sitemaps: list[str] = field(default_factory=list)  # кандидаты карт сайта
    list_pages: list[str] = field(default_factory=list)  # страницы-списки (главная — всегда)


def _month_sitemap() -> str:
    now = datetime.now(UTC)
    return f"https://ru.euronews.com/sitemaps/ru/articles-{now.year}-{now.month}.xml"


OUTLETS = [
    Outlet(
        "meduza",
        "Медуза",
        "https://meduza.io/",
        r"meduza\.io/(news|feature|slides|cards|episodes|shapito|razbor)/\d{4}/\d{2}/\d{2}/",
        feeds=["https://meduza.io/rss/all", "https://meduza.io/rss2/all"],
    ),
    Outlet(
        "tvrain",
        "Дождь",
        "https://tvrain.tv/",
        r"tvrain\.tv/(news|teleshow/[^/]+)/[^/?#]+/?$",
        feeds=["https://tvrain.tv/export/rss/all.xml", "https://tvrain.tv/export/rss/news.xml"],
        list_pages=["https://tvrain.tv/news/"],
    ),
    Outlet(
        "euronews",
        "Euronews (ru)",
        "https://ru.euronews.com/",
        r"ru\.euronews\.com/([a-z-]+/)?\d{4}/\d{2}/\d{2}/",
        feeds=["https://ru.euronews.com/rss"],
        sitemaps=[_month_sitemap()],
    ),
    Outlet(
        "svtv",
        "SVTV",
        "https://svtv.org/",
        r"svtv\.org/[a-z-]+/\d{4}-\d{2}-\d{2}/[^/?#]+/?$",
        feeds=["https://svtv.org/feed/rss/", "https://svtv.org/news/rss/"],
        sitemaps=["https://svtv.org/sitemap.xml"],
        list_pages=["https://svtv.org/news/"],
    ),
    Outlet(
        "fontanka",
        "Фонтанка",
        "https://www.fontanka.ru/",
        r"fontanka\.ru/\d{4}/\d{2}/\d{2}/\d+/?$",
        feeds=["https://www.fontanka.ru/rss-feeds/rss.xml"],
        list_pages=["https://www.fontanka.ru/24hours.html"],
    ),
    Outlet(
        "doxa",
        "DOXA",
        "https://doxa.team/",
        r"doxa\.team/(news|articles)/[^/?#]+/?$",
        feeds=["https://doxa.team/rss", "https://doxa.team/feed", "https://doxa.team/rss.xml"],
        sitemaps=["https://doxa.team/sitemap.xml"],
        list_pages=["https://doxa.team/news"],
    ),
    Outlet(
        "vedomosti",
        "Ведомости",
        "https://www.vedomosti.ru/",
        r"vedomosti\.ru/[a-z_]+/[a-z_]+/\d{4}/\d{2}/\d{2}/\d+",
        feeds=[
            "https://www.vedomosti.ru/rss/news.xml",
            "https://www.vedomosti.ru/rss/news",
            "https://www.vedomosti.ru/rss/articles",
        ],
        list_pages=["https://www.vedomosti.ru/newsline"],
    ),
    Outlet(
        "kommersant",
        "Коммерсантъ",
        "https://www.kommersant.ru/",
        r"kommersant\.ru/doc/\d+",
        feeds=[
            "https://www.kommersant.ru/RSS/news.xml",
            "https://www.kommersant.ru/RSS/main.xml",
        ],
        list_pages=["https://www.kommersant.ru/lenta"],
    ),
]


# ---------------------------------------------------------------- модели результата
@dataclass
class Link:
    url: str
    title: str = ""
    published: str = ""  # как в ленте/карте сайта
    day: str = ""  # разобранная дата YYYY-MM-DD (из ленты, карты сайта или адреса)
    feed_text_len: int = 0  # длина текста прямо в ленте (анонс или полный текст)
    categories: list[str] = field(default_factory=list)


@dataclass
class ArticleCheck:
    url: str
    status: int | str
    title: str = ""
    text_len: int = 0
    text_head: str = ""
    text_tail: str = ""
    paywall: bool = False
    date: str = ""
    author: str = ""
    html_len: int = 0
    feed_date: str = ""
    feed_text_len: int = 0
    categories: list[str] = field(default_factory=list)
    suspect: list[str] = field(default_factory=list)
    looks_js: bool = False
    error: str = ""


@dataclass
class OutletResult:
    slug: str
    name: str
    robots: dict = field(default_factory=dict)
    homepage_status: int | str = ""
    homepage_links: int = 0
    homepage_fresh: int = 0  # ссылок с главной с датой не старше FRESH_DAYS
    homepage_newest: str = ""  # самая свежая дата среди ссылок с главной (по адресам)
    discovery: list[dict] = field(default_factory=list)  # всё, что пробовали
    method: str = ""  # rss | sitemap | list | none
    method_url: str = ""
    links_found: int = 0
    newest: str = ""  # самая свежая дата среди найденных ссылок
    oldest: str = ""
    homepage_in_method_pct: float = 0.0  # какая доля ссылок с главной есть в источнике
    rejected_feed: dict = field(default_factory=dict)  # лента, от которой отказались
    articles: list[ArticleCheck] = field(default_factory=list)
    stats: dict = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)
    verdict: str = ""
    verdict_reason: str = ""
    exclusion_candidates: dict = field(default_factory=dict)
    top_categories: dict = field(default_factory=dict)


# ---------------------------------------------------------------- утилиты
def canonical(url: str) -> str:
    """Ссылка без меток отслеживания, якоря и завершающего слэша."""
    p = urlparse(url)
    query = "&".join(
        kv
        for kv in p.query.split("&")
        if kv and not kv.split("=")[0].lower().startswith(TRACKING_PARAMS)
    )
    path = p.path.rstrip("/") or "/"
    netloc = p.netloc.lower().removeprefix("www.")
    return urlunparse((p.scheme, netloc, path, "", query, ""))


def parse_day(text: str) -> str:
    """Дата из строки любого вида → YYYY-MM-DD (или пустая строка)."""
    if not text:
        return ""

    def make(y: str, mo: int | str, d: str) -> str:
        try:
            return date(int(y), int(mo), int(d)).isoformat()
        except ValueError:
            return ""

    # Только правдоподобные годы 2000–2099 и не внутри длинных чисел (id в адресах).
    for rx in (
        r"(?<!\d)(20\d{2})-(\d{2})-(\d{2})(?!\d)",
        r"(?<!\d)(20\d{2})/(\d{2})/(\d{2})(?!\d)",
    ):
        for m in re.finditer(rx, text):
            if day := make(*m.groups()):
                return day
    try:  # RFC 822: «Sun, 20 Dec 2026 10:00:00 +0000»
        return parsedate_to_datetime(text).date().isoformat()
    except (TypeError, ValueError, IndexError):
        pass
    m = re.search(r"(\d{1,2})\s+([А-Яа-яё]{3})[а-яё]*\.?\s+(20\d{2})", text)
    if m and m.group(2).lower() in RU_MONTHS:
        return make(m.group(3), RU_MONTHS[m.group(2).lower()], m.group(1))
    return ""


def days_old(day: str, today: date) -> int | None:
    return (today - date.fromisoformat(day)).days if day else None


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
        host = urlparse(homepage).netloc
        resp = await self.get(root + "/robots.txt")
        info: dict = {"url": root + "/robots.txt"}
        if isinstance(resp, Exception):
            info["status"] = f"error: {type(resp).__name__}"
            self.robots[host] = None
            return info
        info["status"] = resp.status_code
        if resp.status_code != 200:
            self.robots[host] = None
            return info
        rp = RobotFileParser()
        rp.parse(resp.text.splitlines())
        self.robots[host] = rp
        info["sitemaps"] = rp.site_maps() or []
        info["allows_homepage"] = rp.can_fetch(USER_AGENT, homepage)
        return info

    def allowed(self, url: str) -> bool:
        p = urlparse(url)
        for host in (p.netloc, "www." + p.netloc, p.netloc.removeprefix("www.")):
            if host in self.robots:
                rp = self.robots[host]
                return True if rp is None else rp.can_fetch(USER_AGENT, url)
        return True


def err(r: httpx.Response | Exception) -> int | str:
    return type(r).__name__ if isinstance(r, Exception) else r.status_code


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
        published = e.get("published", "") or e.get("updated", "")
        cats = [t.get("term", "").strip() for t in e.get("tags", []) if t.get("term")]
        links.append(
            Link(
                canonical(url),
                e.get("title", "").strip(),
                published,
                parse_day(published) or parse_day(url),
                len(text.strip()),
                cats,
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
        pub = u.xpath("string(.//*[local-name()='publication_date'])").strip() or lastmod
        url = canonical(loc.strip())
        links.append(Link(url, title, pub, parse_day(pub) or parse_day(url)))
    links.sort(key=lambda link: link.day, reverse=True)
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


def links_from_page(page_html: str, base: str, pattern: str) -> list[Link]:
    """Ссылки на материалы со страницы-списка в порядке появления."""
    try:
        doc = html.fromstring(page_html)
    except (etree.ParserError, ValueError):
        return []
    rx = re.compile(pattern)
    seen, out = set(), []
    for a in doc.xpath("//a[@href]"):
        url = canonical(urljoin(base, a.get("href")))
        if not rx.search(url) or url in seen:
            continue
        seen.add(url)
        out.append(Link(url, " ".join(a.text_content().split())[:200], day=parse_day(url)))
    return out


def freshness(links: list[Link]) -> tuple[str, str]:
    days = sorted(link.day for link in links if link.day)
    return (days[-1], days[0]) if days else ("", "")


async def discover(outlet: Outlet, f: Fetcher, res: OutletResult, today: date) -> list[Link]:
    rx = re.compile(outlet.article_pattern)

    # 0. Главная — эталон свежих материалов.
    hp = await f.get(outlet.homepage)
    hp_html = ""
    if isinstance(hp, Exception):
        res.homepage_status = f"error: {type(hp).__name__}: {str(hp)[:120]}"
    else:
        res.homepage_status = hp.status_code
        hp_html = hp.text if hp.status_code == 200 else ""
    hp_links = links_from_page(hp_html, outlet.homepage, outlet.article_pattern)
    hp_urls = {link.url for link in hp_links}
    res.homepage_links = len(hp_links)
    res.homepage_fresh = sum(
        1 for link in hp_links if link.day and days_old(link.day, today) <= FRESH_DAYS
    )
    res.homepage_newest = freshness(hp_links)[0]

    def overlap(links: list[Link]) -> float:
        if not hp_urls:
            return 0.0
        return round(100 * len(hp_urls & {link.url for link in links}) / len(hp_urls), 1)

    # 1. Ленты: известные адреса + автообнаружение.
    candidates = list(outlet.feeds)
    for u in discover_feed_links(hp_html, outlet.homepage):
        if u not in candidates:
            candidates.append(u)
    best: tuple[str, list[Link]] | None = None
    for url in candidates:
        r = await f.get(url)
        items = (
            parse_feed(r.content) if not isinstance(r, Exception) and r.status_code == 200 else []
        )
        entry = {"kind": "rss", "url": url, "result": err(r), "items": len(items)}
        if items:
            entry["newest"], entry["oldest"] = freshness(items)
            entry["homepage_overlap_pct"] = overlap(items)
        res.discovery.append(entry)
        if items and (best is None or len(items) > len(best[1])):
            best = (url, items)

    if best:
        newest, oldest = freshness(best[1])
        age = days_old(newest, today)
        homepage_is_newer = bool(res.homepage_newest) and res.homepage_newest > newest
        if age is not None and age > STALE_DAYS and homepage_is_newer:
            res.rejected_feed = {"url": best[0], "newest": newest, "age_days": age}
            res.warnings.append(
                f"лента {best[0]} застряла: самый свежий материал {newest} ({age} дн. назад), "
                f"а на главной есть материалы от {res.homepage_newest}"
            )
        else:
            res.method, res.method_url = "rss", best[0]
            res.newest, res.oldest = newest, oldest
            res.homepage_in_method_pct = overlap(best[1])
            return best[1]

    # 2. Карты сайта: заданные + из robots.txt. Только ссылки на материалы.
    sitemaps = list(outlet.sitemaps)
    for s in res.robots.get("sitemaps", []):
        if s not in sitemaps:
            sitemaps.append(s)
    for url in sitemaps[:6]:
        r = await f.get(url)
        if isinstance(r, Exception) or r.status_code != 200:
            res.discovery.append({"kind": "sitemap", "url": url, "result": err(r)})
            continue
        links, nested = parse_sitemap(r.content)
        if not links and nested:
            # Индекс карт: пробуем самые свежие вложенные (по имени обычно видно дату).
            for sub in sorted(nested, reverse=True)[:3]:
                r2 = await f.get(sub)
                if isinstance(r2, Exception) or r2.status_code != 200:
                    continue
                links, _ = parse_sitemap(r2.content)
                if links:
                    url = sub
                    break
        articles = [link for link in links if rx.search(link.url)]
        entry = {"kind": "sitemap", "url": url, "result": 200, "items": len(links),
                 "article_items": len(articles)}  # fmt: skip
        if articles:
            entry["newest"], entry["oldest"] = freshness(articles)
        res.discovery.append(entry)
        age = days_old(entry.get("newest", ""), today)
        if articles and (age is None or age <= STALE_DAYS):
            res.method, res.method_url = "sitemap", url
            res.newest, res.oldest = freshness(articles)
            res.homepage_in_method_pct = overlap(articles)
            return articles

    # 3. Страницы-списки, последней — главная.
    for url in [*outlet.list_pages, outlet.homepage]:
        if url == outlet.homepage:
            links = hp_links
            res.discovery.append({"kind": "list", "url": url, "result": res.homepage_status,
                                  "items": len(links)})  # fmt: skip
        else:
            r = await f.get(url)
            ok = not isinstance(r, Exception) and r.status_code == 200
            links = links_from_page(r.text, url, outlet.article_pattern) if ok else []
            res.discovery.append({"kind": "list", "url": url, "result": err(r),
                                  "items": len(links)})  # fmt: skip
        if links:
            res.method, res.method_url = "list", url
            # Закреплённые наверху старые материалы уводим вниз, если в адресах есть даты.
            if any(link.day for link in links):
                links = sorted(links, key=lambda link: link.day, reverse=True)
            res.newest, res.oldest = freshness(links)
            res.homepage_in_method_pct = overlap(links)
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
    chk = ArticleCheck(
        link.url,
        "",
        feed_date=link.published or link.day,
        feed_text_len=link.feed_text_len,
        categories=link.categories,
    )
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
        text = (d.get("text") or "").strip()
        chk.title = (d.get("title") or link.title or "").strip()
        chk.text_len = len(text)
        flat = " ".join(text.split())
        chk.text_head = flat[:200]
        chk.text_tail = flat[-200:]
        chk.paywall = bool(PAYWALL_RX.search(flat[-400:]) or PAYWALL_RX.search(page[-30000:]))
        chk.date = d.get("date") or ""
        chk.author = d.get("author") or ""
    else:
        chk.title = link.title
    if chk.title:
        chk.suspect = sorted(set(chk.suspect) | set(suspects(link.url, chk.title)))
    chk.looks_js = looks_js_rendered(page, chk.text_len)
    if samples is not None:
        samples.mkdir(parents=True, exist_ok=True)
        n = len(list(samples.glob("*.html")))
        if n < 3:
            (samples / f"{n + 1}.html").write_text(page, encoding="utf-8")
    return chk


def pct(n: int, d: int) -> float:
    return round(100 * n / d, 1) if d else 0.0


def summarize(res: OutletResult, today: date) -> None:
    ok = [a for a in res.articles if a.status == 200]
    total = len(res.articles)
    good_text = [a for a in ok if a.text_len >= MIN_TEXT]
    with_date = [a for a in ok if a.date or parse_day(a.feed_date)]
    lens = [a.text_len for a in ok if a.text_len]
    authors = Counter(a.author for a in ok if a.author)
    res.stats = {
        "checked": total,
        "http_ok": len(ok),
        "http_ok_pct": pct(len(ok), total),
        "text_ge_300_pct": pct(len(good_text), len(ok)),
        "date_pct": pct(len(with_date), len(ok)),
        "date_from_page_pct": pct(sum(1 for a in ok if a.date), len(ok)),
        "author_pct": pct(sum(authors.values()), len(ok)),
        "distinct_authors": len(authors),
        "median_text_len": int(statistics.median(lens)) if lens else 0,
        "feed_full_text_pct": pct(sum(1 for a in res.articles if a.feed_text_len >= 1500), total),
        "js_suspect": sum(1 for a in ok if a.looks_js),
        "paywall_pct": pct(sum(1 for a in ok if a.paywall), len(ok)),
        "statuses": dict(Counter(str(a.status) for a in res.articles)),
    }
    if len(authors) == 1 and len(ok) >= 5:
        res.warnings.append(
            f"автор у всех материалов один и тот же («{next(iter(authors))}») — "
            "это название издания, а не автор"
        )
    if s_paywall := res.stats["paywall_pct"]:
        res.warnings.append(
            f"у {s_paywall}% материалов есть признаки платного доступа — текст может быть "
            "обрезан; проверить конец текста (text_tail в results.json)"
        )
    if res.method == "rss" and res.homepage_links and res.homepage_in_method_pct < 50:
        res.warnings.append(
            f"в ленте только {res.homepage_in_method_pct}% материалов с главной — "
            "лента может быть неполной"
        )
    if res.method == "list" and not res.newest:
        res.warnings.append("на странице-списке нет дат в адресах — дату берём со страницы")

    heads = Counter(a.text_head[:60] for a in ok if len(a.text_head) >= 60)
    repeated, repeated_n = heads.most_common(1)[0] if heads else ("", 0)
    has_boilerplate = repeated_n >= 3 and repeated_n >= 0.4 * len(ok)
    if has_boilerplate:
        res.stats["repeated_text_start"] = {"text": repeated, "articles": repeated_n}
        res.warnings.append(
            f"у {repeated_n} из {len(ok)} материалов текст начинается одинаково: «{repeated}…» "
            "— это служебная плашка, её нужно вырезать до построения лида"
        )

    cnt = Counter(s for a in res.articles for s in a.suspect)
    short = Counter(s for a in ok if a.text_len < MIN_TEXT for s in a.suspect)
    res.exclusion_candidates = {
        k: {"seen": v, "short_text": short.get(k, 0)} for k, v in cnt.most_common()
    }
    res.top_categories = dict(
        Counter(c for a in res.articles for c in a.categories).most_common(15)
    )

    s = res.stats
    age = days_old(res.newest, today)
    blocked = res.homepage_status != 200 and res.method == "none"
    if blocked or (total and s["http_ok_pct"] < 50):
        res.verdict = "недоступно"
        res.verdict_reason = f"главная: {res.homepage_status}; статусы материалов: {s['statuses']}"
    elif age is not None and age > STALE_DAYS:
        res.verdict = "издание не обновляется"
        res.verdict_reason = (
            f"самый свежий материал и в источнике, и на главной — {res.newest} "
            f"({age} дн. назад); сбор технически работает ({res.method}: {res.method_url})"
        )
    elif res.method == "none":
        res.verdict = "лента не найдена"
        res.verdict_reason = (
            "не найдено ни ленты, ни карты сайта, ни ссылок на главной — "
            "нужно вручную найти страницу-список и задать шаблон ссылок"
        )
    elif s["js_suspect"] >= max(3, len(ok) // 3):
        res.verdict = "нужен браузер"
        res.verdict_reason = (
            f"у {s['js_suspect']} из {len(ok)} страниц текст не извлекается, "
            "а разметка похожа на JS-приложение"
        )
    elif has_boilerplate:
        res.verdict = "нужны селекторы"
        res.verdict_reason = (
            f"источник {res.method}: {res.method_url}; текст извлекается, но вместе со "
            "служебной плашкой в начале — нужен селектор или правило вырезания"
        )
    elif s["text_ge_300_pct"] < 80 or s["date_pct"] < 80:
        res.verdict = "нужны селекторы"
        res.verdict_reason = (
            f"текст ≥{MIN_TEXT} у {s['text_ge_300_pct']}%, дата у {s['date_pct']}% — "
            "общий извлекатель справляется плохо (или в выборке много видео и коротких "
            "материалов, см. правила исключения)"
        )
    elif res.method == "rss":
        res.verdict = "RSS, всё хорошо"
        res.verdict_reason = f"лента {res.method_url}, самый свежий материал {res.newest}"
    elif res.method == "sitemap":
        res.verdict = "карта сайта, всё хорошо"
        res.verdict_reason = f"{res.method_url}, самый свежий материал {res.newest}"
    else:
        res.verdict = "нужна страница-список"
        res.verdict_reason = f"ссылки со страницы {res.method_url}, извлечение текста хорошее"


async def recon_outlet(
    outlet: Outlet,
    client: httpx.AsyncClient,
    limit: int,
    samples_dir: Path | None,
    delay: float = DELAY,
    today: date | None = None,
) -> OutletResult:
    today = today or datetime.now(UTC).date()
    f = Fetcher(client, delay)
    res = OutletResult(outlet.slug, outlet.name)
    try:
        res.robots = await f.load_robots(outlet.homepage)
        links = await discover(outlet, f, res, today)
        res.links_found = len(links)
        sd = samples_dir / outlet.slug if samples_dir else None
        for link in links[:limit]:
            res.articles.append(await check_article(link, f, sd))
        summarize(res, today)
    except Exception:  # ошибка в одном издании не роняет разведку остальных
        res.verdict = "ошибка разведки"
        res.verdict_reason = traceback.format_exc()[-1500:]
        print(f"[{outlet.slug}] {res.verdict_reason}", file=sys.stderr)
    return res


# ---------------------------------------------------------------- отчёт
def render_report(results: list[OutletResult], started: str) -> str:
    out = [
        f"# Разведка изданий — сырой отчёт\n\n*Прогон {started}. User-Agent: `{USER_AGENT}`. "
        f"Порог текста: {MIN_TEXT} символов. Лента считается застрявшей, если самый свежий "
        f"материал старше {STALE_DAYS} дн.*\n",
        "| Издание | Вердикт | Способ | Ссылок | Свежайший | С главной в источнике "
        "| HTTP 200 | Текст ≥300 | Дата | Медиана текста | Полный текст в ленте |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in results:
        s = r.stats
        out.append(
            f"| {r.name} | **{r.verdict}** | {r.method} | {r.links_found} | {r.newest} | "
            f"{r.homepage_in_method_pct}% | {s.get('http_ok_pct', 0)}% | "
            f"{s.get('text_ge_300_pct', 0)}% | {s.get('date_pct', 0)}% | "
            f"{s.get('median_text_len', 0)} | {s.get('feed_full_text_pct', 0)}% |"
        )
    for r in results:
        out.append(f"\n## {r.name} (`{r.slug}`)\n")
        if r.verdict == "ошибка разведки":
            out.append(f"- **Вердикт:** {r.verdict}\n\n```text\n{r.verdict_reason}\n```")
        else:
            out.append(f"- **Вердикт:** {r.verdict} — {r.verdict_reason}")
        for w in r.warnings:
            out.append(f"- ⚠ {w}")
        out.append(
            f"- **Главная:** {r.homepage_status}, ссылок на материалы {r.homepage_links} "
            f"(свежих за {FRESH_DAYS} дн.: {r.homepage_fresh}); **robots.txt:** "
            f"{r.robots.get('status')}, карты сайта: {r.robots.get('sitemaps', [])}"
        )
        out.append(
            f"- **Способ сбора:** {r.method} {r.method_url}; даты {r.oldest} … {r.newest}; "
            f"авторов: {r.stats.get('distinct_authors', 0)}"
        )
        out.append("- **Что пробовали:**")
        for d in r.discovery:
            extra = "".join(
                f", {k}: {d[k]}"
                for k in ("items", "article_items", "newest", "homepage_overlap_pct")
                if k in d
            )
            out.append(f"  - {d['kind']} `{d['url']}` → {d['result']}{extra}")
        if r.exclusion_candidates:
            out.append(
                "- **Кандидаты в правила исключения** (встречено / из них с коротким текстом):"
            )
            for k, v in r.exclusion_candidates.items():
                out.append(f"  - `{k}`: {v['seen']} / {v['short_text']}")
        if r.top_categories:
            cats = ", ".join(f"{k} ({v})" for k, v in r.top_categories.items())
            out.append(f"- **Рубрики в ленте:** {cats}")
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
        print(f"{r.slug:10} {r.verdict:25} {r.method:8} {r.newest} {r.warnings}")


if __name__ == "__main__":
    asyncio.run(main())
