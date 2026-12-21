"""Правила исключения ленты (Feed.config). Возвращают причину пропуска или None."""

import re

from app.ingest.discover import Link


def skip_before_fetch(link: Link, config: dict) -> str | None:
    """Проверки, для которых не нужно загружать страницу."""
    url = link.canonical_url
    for pattern in config.get("exclude_url_patterns", []):
        if re.search(pattern, url):
            return f"адрес подходит под правило «{pattern}»"
    excluded = {c.casefold() for c in config.get("exclude_categories", [])}
    for cat in link.categories:
        if cat.casefold() in excluded:
            return f"рубрика «{cat}»"
    for pattern in config.get("exclude_title_patterns", []):
        if re.search(pattern, link.title, re.IGNORECASE):
            return f"заголовок подходит под правило «{pattern}»"
    return None


def skip_after_extract(text: str, config: dict) -> str | None:
    """Проверки по извлечённому тексту."""
    limit = config.get("max_text_chars")
    if limit and len(text) > limit:
        return f"текст длиннее {limit} символов (хроника или дайджест)"
    minimum = config.get("min_text_chars", 0)
    if minimum and len(text) < minimum:
        return f"текст короче {minimum} символов"
    return None
