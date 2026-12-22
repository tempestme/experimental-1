"""Начальные данные: 8 изданий, их ленты и настройки по итогам разведки.

Источник правил — docs/research/outlets.md.
Seed идемпотентный: добавляет то, чего нет. Из существующего обновляет только правила лент
(`Feed.config`) — они принадлежат коду. Всё, что меняется в админке (режим, интервал,
названия, выключатель расписания), seed не трогает.

Запуск: `make seed`.
"""

from typing import Any

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db.models import SCHEDULE_ENABLED, Feed, Outlet, Setting

# Правила ленты (Feed.config):
#   exclude_url_patterns    — регулярные выражения по канонической ссылке: такие пропускаем
#   exclude_categories      — рубрики из RSS, которые пропускаем
#   max_text_chars          — длиннее — пропускаем (хабы-хроники)
#   strip_paragraphs_starting_with — абзацы-плашки, которые вырезаем из текста
#   remove_classes          — HTML-классы элементов, которые вырезаем до извлечения (сноски)
#   article_pattern         — для страницы-списка: какие ссылки считать материалами
#   sort_by_url_date        — для страницы-списка: сортировать по дате из адреса
#   use_author              — заполнять ли автора (у многих изданий там название издания)
OUTLETS: list[dict[str, Any]] = [
    {
        "slug": "meduza",
        "name": "Медуза",
        "homepage_url": "https://meduza.io/",
        "feeds": [
            {
                "name": "Медуза — все материалы",
                "kind": "rss",
                "url": "https://meduza.io/rss/all",
                "config": {
                    "exclude_url_patterns": [r"/feature/\d{4}/\d{2}/\d{2}/voyna$"],
                    "use_author": False,
                },
            }
        ],
    },
    {
        "slug": "tvrain",
        "name": "Дождь",
        "homepage_url": "https://tvrain.tv/",
        "feeds": [
            {
                "name": "Дождь — все материалы",
                "kind": "rss",
                "url": "https://tvrain.tv/export/rss/all.xml",
                "config": {"exclude_url_patterns": ["/teleshow/"], "use_author": False},
            }
        ],
    },
    {
        "slug": "euronews",
        "name": "Euronews (ru)",
        "homepage_url": "https://ru.euronews.com/",
        "feeds": [
            {
                "name": "Euronews — все материалы",
                "kind": "rss",
                "url": "https://ru.euronews.com/rss",
                "config": {"exclude_url_patterns": ["/video/"], "use_author": True},
            }
        ],
    },
    {
        "slug": "svtv",
        "name": "SVTV",
        "homepage_url": "https://svtv.org/",
        "notes": "С 10.11.2026 не публикует новое. Лента в режиме «Вручную» до оживления.",
        "feeds": [
            {
                "name": "SVTV — все материалы",
                "kind": "rss",
                "url": "https://svtv.org/feed/rss/",
                "mode": "manual",
                "config": {"use_author": False},
            }
        ],
    },
    {
        "slug": "fontanka",
        "name": "Фонтанка",
        "homepage_url": "https://www.fontanka.ru/",
        "feeds": [
            {
                "name": "Фонтанка — все материалы",
                "kind": "rss",
                "url": "https://www.fontanka.ru/rss-feeds/rss.xml",
                "config": {
                    "exclude_categories": ["Образ жизни", "Еда", "Авто", "Спорт"],
                    "use_author": True,
                },
            }
        ],
    },
    {
        "slug": "doxa",
        "name": "DOXA",
        "homepage_url": "https://doxa.team/",
        "feeds": [
            {
                "name": "DOXA — новости (страница-список)",
                "kind": "html_list",
                "url": "https://doxa.team/news",
                "poll_minutes": 30,
                "config": {
                    "article_pattern": r"doxa\.team/news/\d{4}-\d{2}-\d{2}-[^/?#]+$",
                    "sort_by_url_date": True,
                    "strip_paragraphs_starting_with": [
                        "Если вы находитесь в России или планируете в нее возвращаться",
                        "Подробнее о том, что можно и нельзя, читайте в карточках",
                    ],
                    # Всплывающие пояснения к терминам: иначе их текст склеивается с основным.
                    "remove_classes": ["note__tooltip"],
                    "max_text_chars": 30000,
                    "use_author": False,
                },
            }
        ],
    },
    {
        "slug": "vedomosti",
        "name": "Ведомости",
        "homepage_url": "https://www.vedomosti.ru/",
        "feeds": [
            {
                "name": "Ведомости — новости",
                "kind": "rss",
                "url": "https://www.vedomosti.ru/rss/news",
                "config": {"use_author": True},
            }
        ],
    },
    {
        "slug": "kommersant",
        "name": "Коммерсантъ",
        "homepage_url": "https://www.kommersant.ru/",
        "feeds": [
            {
                "name": "Коммерсантъ — новости",
                "kind": "rss",
                "url": "https://www.kommersant.ru/RSS/news.xml",
                "config": {"use_author": False},
            }
        ],
    },
]

# Сбор по расписанию по умолчанию выключен: включается в админке на странице «Сбор».
SETTINGS: dict[str, Any] = {SCHEDULE_ENABLED: False}


def seed(session: Session) -> dict[str, int]:
    """Добавляет недостающие издания, ленты и настройки. Возвращает, сколько добавлено."""
    added = {"outlets": 0, "feeds": 0, "settings": 0, "rules_updated": 0}
    for data in OUTLETS:
        outlet = session.scalar(select(Outlet).where(Outlet.slug == data["slug"]))
        if outlet is None:
            outlet = Outlet(
                slug=data["slug"],
                name=data["name"],
                homepage_url=data["homepage_url"],
                notes=data.get("notes"),
            )
            session.add(outlet)
            session.flush()
            added["outlets"] += 1
        for f in data["feeds"]:
            existing = session.scalar(
                select(Feed).where(Feed.outlet_id == outlet.id, Feed.url == f["url"])
            )
            if existing is not None:
                if existing.config != f.get("config", {}):
                    existing.config = f.get("config", {})
                    added["rules_updated"] += 1
            else:
                session.add(
                    Feed(
                        outlet_id=outlet.id,
                        name=f["name"],
                        kind=f["kind"],
                        url=f["url"],
                        config=f.get("config", {}),
                        mode=f.get("mode", "auto"),
                        poll_minutes=f.get("poll_minutes", 15),
                    )
                )
                added["feeds"] += 1
    for key, value in SETTINGS.items():
        if session.get(Setting, key) is None:
            session.add(Setting(key=key, value=value))
            added["settings"] += 1
    session.commit()
    return added


def main() -> None:
    engine = create_engine(get_settings().sqlalchemy_url)
    with Session(engine) as session:
        print("seed: добавлено", seed(session))
    engine.dispose()


if __name__ == "__main__":
    main()
