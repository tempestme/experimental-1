"""Канонические ссылки и разбор дат."""

import re
from datetime import UTC, date, datetime
from email.utils import parsedate_to_datetime
from urllib.parse import urlparse, urlunparse

# Параметры, которые не меняют материал: метки отслеживания и источника перехода.
TRACKING_PARAMS = ("utm_", "fbclid", "gclid", "yclid", "from", "ref", "rss")

RU_MONTHS = {
    "янв": 1, "фев": 2, "мар": 3, "апр": 4, "мая": 5, "май": 5, "июн": 6,
    "июл": 7, "авг": 8, "сен": 9, "окт": 10, "ноя": 11, "дек": 12,
}  # fmt: skip


def canonical(url: str) -> str:
    """Ссылка без меток отслеживания, якоря, `www.` и завершающего слэша."""
    p = urlparse(url.strip())
    query = "&".join(
        kv
        for kv in p.query.split("&")
        if kv and not kv.split("=")[0].lower().startswith(TRACKING_PARAMS)
    )
    path = p.path.rstrip("/") or "/"
    netloc = p.netloc.lower().removeprefix("www.")
    return urlunparse((p.scheme.lower() or "https", netloc, path, "", query, ""))


def _make(y: str, m: int | str, d: str) -> date | None:
    try:
        return date(int(y), int(m), int(d))
    except ValueError:
        return None


def parse_date(text: str | None) -> date | None:
    """Дата из ISO 8601, адреса (2026/12/21, 2026-12-21) или русской записи «10 Ноя 2026»."""
    if not text:
        return None
    for rx in (
        r"(?<!\d)(20\d{2})-(\d{2})-(\d{2})(?!\d)",
        r"(?<!\d)(20\d{2})/(\d{2})/(\d{2})(?!\d)",
    ):
        for m in re.finditer(rx, text):
            if d := _make(*m.groups()):
                return d
    m = re.search(r"(\d{1,2})\s+([А-Яа-яё]{3})[а-яё]*\.?\s+(20\d{2})", text)
    if m and m.group(2).lower() in RU_MONTHS:
        return _make(m.group(3), RU_MONTHS[m.group(2).lower()], m.group(1))
    return None


def parse_datetime(text: str | None) -> datetime | None:
    """Момент публикации: RFC 822 (ленты), ISO 8601; иначе — полночь даты по UTC."""
    if not text:
        return None
    try:
        dt = parsedate_to_datetime(text)
        return dt if dt.tzinfo else dt.replace(tzinfo=UTC)
    except (TypeError, ValueError, IndexError):
        pass
    try:
        dt = datetime.fromisoformat(text.strip().replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=UTC)
    except ValueError:
        pass
    d = parse_date(text)
    return datetime(d.year, d.month, d.day, tzinfo=UTC) if d else None
