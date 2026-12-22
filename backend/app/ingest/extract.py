"""Извлечение текста из страницы и построение лида."""

import hashlib
from dataclasses import dataclass
from datetime import datetime

import trafilatura
from lxml import etree, html

from app.ingest.urls import parse_datetime

EXCERPT_PARAGRAPHS = 3
EXCERPT_MAX_CHARS = 1200


@dataclass
class Extracted:
    title: str
    text: str
    author: str | None
    published_at: datetime | None
    language: str | None

    @property
    def content_hash(self) -> str:
        return hashlib.sha256(self.text.encode()).hexdigest()


def remove_classes(page: str, classes: list[str]) -> str:
    """Вырезать из страницы элементы с указанными классами (сноски, всплывающие пояснения)."""
    if not classes:
        return page
    try:
        tree = html.fromstring(page)
    except (etree.ParserError, ValueError):
        return page
    for cls in classes:
        xpath = f"//*[contains(concat(' ', normalize-space(@class), ' '), ' {cls} ')]"
        for el in tree.xpath(xpath):
            el.drop_tree()  # хвостовой текст элемента сохраняется
    return html.tostring(tree, encoding="unicode")


def extract(page: str, url: str, config: dict) -> Extracted:
    page = remove_classes(page, config.get("remove_classes", []))
    doc = trafilatura.bare_extraction(
        page, url=url, with_metadata=True, include_comments=False, favor_precision=True
    )
    d = (doc if isinstance(doc, dict) else doc.as_dict()) if doc is not None else {}
    paragraphs = [p.strip() for p in (d.get("text") or "").split("\n") if p.strip()]
    prefixes = config.get("strip_paragraphs_starting_with", [])
    paragraphs = [p for p in paragraphs if not any(p.startswith(x) for x in prefixes)]
    author = (d.get("author") or "").strip() or None
    return Extracted(
        title=(d.get("title") or "").strip(),
        text="\n\n".join(paragraphs),
        author=author if config.get("use_author") else None,
        published_at=parse_datetime(d.get("date")),
        language=d.get("language"),
    )


def make_excerpt(
    title: str, text: str, paragraphs: int = EXCERPT_PARAGRAPHS, max_chars: int = EXCERPT_MAX_CHARS
) -> str:
    """Лид: заголовок + первые абзацы, не длиннее max_chars (обрезка по границе слова)."""
    parts = [title.strip()] if title.strip() else []
    parts += [p for p in text.split("\n\n") if p.strip()][:paragraphs]
    excerpt = "\n\n".join(parts)
    if len(excerpt) <= max_chars:
        return excerpt
    cut = excerpt[:max_chars]
    return cut[: cut.rfind(" ")].rstrip(" ,.;:—-") + "…" if " " in cut else cut
