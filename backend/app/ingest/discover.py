"""Список ссылок на материалы из ленты: RSS, карта сайта или страница-список."""

import re
from dataclasses import dataclass, field
from datetime import UTC, datetime
from urllib.parse import urljoin

import feedparser
from lxml import etree, html

from app.ingest.urls import canonical, parse_date, parse_datetime


@dataclass
class Link:
    url: str  # как в ленте
    title: str = ""
    published_at: datetime | None = None
    categories: list[str] = field(default_factory=list)

    @property
    def canonical_url(self) -> str:
        return canonical(self.url)


def from_rss(body: bytes) -> list[Link]:
    parsed = feedparser.parse(body)
    links = []
    for e in parsed.entries:
        if not e.get("link"):
            continue
        published = None
        if e.get("published_parsed"):
            published = datetime(*e.published_parsed[:6], tzinfo=UTC)
        else:  # например, русские месяцы у SVTV — feedparser их не понимает
            published = parse_datetime(e.get("published") or e.get("updated"))
        cats = [t.get("term", "").strip() for t in e.get("tags", []) if t.get("term")]
        links.append(Link(e.link, (e.get("title") or "").strip(), published, cats))
    return links


def from_sitemap(body: bytes) -> list[Link]:
    try:
        root = etree.fromstring(body, parser=etree.XMLParser(recover=True, huge_tree=True))
    except etree.XMLSyntaxError:
        return []
    if root is None:
        return []
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    links = []
    for u in root.xpath("//s:url", namespaces=ns):
        loc = u.findtext("s:loc", namespaces=ns)
        if not loc:
            continue
        pub = u.xpath("string(.//*[local-name()='publication_date'])").strip()
        lastmod = u.findtext("s:lastmod", namespaces=ns) or ""
        title = u.xpath("string(.//*[local-name()='title'])").strip()
        links.append(Link(loc.strip(), title, parse_datetime(pub or lastmod)))
    return sorted(
        links, key=lambda x: x.published_at or datetime.min.replace(tzinfo=UTC), reverse=True
    )


def from_list_page(page: str, base_url: str, pattern: str, sort_by_url_date: bool) -> list[Link]:
    """Ссылки со страницы-списка, подходящие под шаблон, без повторов."""
    try:
        doc = html.fromstring(page)
    except (etree.ParserError, ValueError):
        return []
    rx = re.compile(pattern)
    seen: set[str] = set()
    links = []
    for a in doc.xpath("//a[@href]"):
        url = urljoin(base_url, a.get("href"))
        key = canonical(url)
        if key in seen or not rx.search(key):
            continue
        seen.add(key)
        d = parse_date(key)
        published = datetime(d.year, d.month, d.day, tzinfo=UTC) if d else None
        links.append(Link(url, " ".join(a.text_content().split())[:300], published))
    if sort_by_url_date:
        # Наверху списка бывают закреплённые старые материалы.
        links.sort(key=lambda x: x.published_at or datetime.min.replace(tzinfo=UTC), reverse=True)
    return links


def discover(kind: str, body: bytes, base_url: str, config: dict) -> list[Link]:
    if kind == "rss":
        return from_rss(body)
    if kind == "sitemap":
        return from_sitemap(body)
    if kind == "html_list":
        return from_list_page(
            body.decode("utf-8", errors="replace"),
            base_url,
            config.get("article_pattern", r"."),
            bool(config.get("sort_by_url_date")),
        )
    raise ValueError(f"Неизвестный тип ленты: {kind}")
