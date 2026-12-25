"""Админка на SQLAdmin: /admin.

Этап 1, минимальная версия: издания, ленты (режим и интервал), оригиналы и журнал сборов
только для чтения, страница «Сбор» с общим выключателем сбора по расписанию.
"""

import hmac
import uuid
from pathlib import Path

from fastapi import FastAPI
from markupsafe import Markup
from sqladmin import Admin, BaseView, ModelView, expose
from sqladmin.authentication import AuthenticationBackend
from sqladmin.filters import ForeignKeyFilter, StaticValuesFilter
from sqladmin.i18n import I18nConfig
from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker
from starlette.requests import Request
from starlette.responses import RedirectResponse, Response
from wtforms import SelectField
from wtforms.validators import NumberRange

from app.config import get_settings
from app.db.models import SCHEDULE_ENABLED, Article, Feed, FeedRun, Outlet, Setting

TEMPLATES = Path(__file__).parent / "templates"

MODE_LABELS = {"auto": "Авто", "manual": "Вручную"}
KIND_LABELS = {"rss": "RSS", "sitemap": "Карта сайта", "html_list": "Страница-список"}
STATUS_LABELS = {
    "discovered": "Найден",
    "fetched": "Загружен",
    "extracted": "Извлечён",
    "failed": "Ошибка",
    "skipped": "Пропущен",
}


class PasswordAuth(AuthenticationBackend):
    """Один пользователь из переменных окружения ADMIN_USERNAME / ADMIN_PASSWORD."""

    async def login(self, request: Request) -> bool:
        s = get_settings()
        form = await request.form()
        if not s.admin_password:
            return False
        ok = hmac.compare_digest(str(form.get("username", "")), s.admin_username) and (
            hmac.compare_digest(str(form.get("password", "")), s.admin_password)
        )
        if ok:
            request.session.update({"admin": s.admin_username})
        return ok

    async def logout(self, request: Request) -> bool:
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> bool:
        return request.session.get("admin") == get_settings().admin_username


def _fmt_dt(model, attr):  # noqa: ANN001
    value = getattr(model, attr.key if hasattr(attr, "key") else attr)
    return value.strftime("%d.%m.%Y %H:%M") if value else "—"


class OutletAdmin(ModelView, model=Outlet):
    name = "Издание"
    name_plural = "Издания"
    icon = "fa-solid fa-newspaper"
    column_list = [Outlet.name, Outlet.slug, Outlet.homepage_url, Outlet.is_active]
    column_labels = {
        Outlet.name: "Название",
        Outlet.slug: "Код",
        Outlet.homepage_url: "Сайт",
        Outlet.is_active: "Включено",
        Outlet.notes: "Заметки",
        Outlet.country: "Страна",
        Outlet.language: "Язык",
        Outlet.feeds: "Ленты",
        Outlet.created_at: "Добавлено",
    }
    column_default_sort = [(Outlet.name, False)]
    form_columns = [Outlet.name, Outlet.slug, Outlet.homepage_url, Outlet.is_active, Outlet.notes]
    can_delete = False


class FeedAdmin(ModelView, model=Feed):
    name = "Лента"
    name_plural = "Ленты"
    icon = "fa-solid fa-rss"
    column_list = [
        Feed.name,
        Feed.kind,
        Feed.mode,
        Feed.poll_minutes,
        Feed.last_success_at,
    ]
    column_details_list = [
        Feed.outlet,
        Feed.name,
        Feed.kind,
        Feed.url,
        Feed.mode,
        Feed.poll_minutes,
        Feed.config,
        Feed.next_poll_at,
        Feed.last_polled_at,
        Feed.last_success_at,
        Feed.last_error,
    ]
    column_labels = {
        Feed.outlet: "Издание",
        Feed.name: "Название",
        Feed.kind: "Тип",
        Feed.url: "Адрес",
        Feed.mode: "Режим",
        Feed.poll_minutes: "Интервал, мин",
        Feed.config: "Правила",
        Feed.next_poll_at: "Следующий сбор",
        Feed.last_polled_at: "Последний сбор",
        Feed.last_success_at: "Последний успешный",
        Feed.last_error: "Последняя ошибка",
    }
    column_formatters = {
        Feed.mode: lambda m, a: MODE_LABELS.get(m.mode, m.mode),
        Feed.kind: lambda m, a: KIND_LABELS.get(m.kind, m.kind),
        Feed.last_success_at: lambda m, a: _fmt_dt(m, "last_success_at"),
        Feed.last_error: lambda m, a: (m.last_error or "")[:80] or "—",
    }
    column_formatters_detail = {
        Feed.mode: lambda m, a: MODE_LABELS.get(m.mode, m.mode),
        Feed.kind: lambda m, a: KIND_LABELS.get(m.kind, m.kind),
    }
    column_default_sort = [(Feed.name, False)]
    # Правила (config) в форме не редактируются: это JSON, его меняем через seed и код.
    form_columns = [Feed.outlet, Feed.name, Feed.kind, Feed.url, Feed.mode, Feed.poll_minutes]
    form_overrides = {"mode": SelectField, "kind": SelectField}
    form_args = {
        "mode": {"choices": list(MODE_LABELS.items()), "label": "Режим"},
        "kind": {"choices": list(KIND_LABELS.items()), "label": "Тип"},
        "poll_minutes": {
            "validators": [NumberRange(min=5, message="Не чаще раза в 5 минут")],
            "label": "Интервал, мин",
        },
    }
    can_delete = False


def _article_title_link(m: Article, _a) -> Markup:
    """Заголовок-ссылка на карточку и под ним начало лида (или причина пропуска/ошибки)."""
    title = m.title or m.canonical_url
    lead = (m.excerpt or "").removeprefix(m.title or "").strip()
    note = _short(lead or m.skip_reason or m.last_error, 220)
    return Markup(
        '<div style="white-space:normal;min-width:18rem;max-width:40rem">'
        '<a href="details/{}" class="fw-bold">{}</a>'
        '<div class="text-secondary small mt-1">{}</div></div>'
    ).format(m.id, title, note)


def _short(text: str | None, limit: int) -> str:
    if not text:
        return "—"
    flat = " ".join(text.split())
    return flat if len(flat) <= limit else flat[:limit].rsplit(" ", 1)[0] + "…"


class ArticleAdmin(ModelView, model=Article):
    name = "Оригинал"
    name_plural = "Оригиналы"
    icon = "fa-solid fa-file-lines"
    can_create = can_edit = can_delete = False
    details_template = "article_details.html"
    page_size = 25
    column_list = [
        Article.title,
        Article.outlet,
        Article.published_at,
        Article.status,
    ]
    # Связи в списке — чтобы шаблон карточки мог показать издание и ленту.
    column_details_list = [
        Article.title,
        Article.outlet,
        Article.feed,
        Article.url,
        Article.published_at,
        Article.author,
        Article.status,
        Article.skip_reason,
        Article.last_error,
        Article.fetch_attempts,
        Article.excerpt,
        Article.full_text,
        Article.discovered_at,
        Article.fetched_at,
        Article.canonical_url,
        Article.content_hash,
    ]
    column_labels = {
        Article.title: "Заголовок и лид",
        Article.excerpt: "Лид",
        Article.outlet: "Издание",
        Article.feed: "Лента",
        Article.published_at: "Опубликован",
        Article.status: "Статус",
        Article.full_text: "Полный текст",
        Article.url: "Ссылка",
        Article.author: "Автор",
    }
    column_formatters = {
        Article.title: _article_title_link,
        Article.status: lambda m, a: STATUS_LABELS.get(m.status, m.status),
        Article.published_at: lambda m, a: (
            m.published_at.strftime("%d.%m %H:%M") if m.published_at else "—"
        ),
    }
    column_searchable_list = [Article.title, Article.full_text]
    column_sortable_list = [Article.published_at, Article.discovered_at, Article.title]
    column_default_sort = [(Article.published_at, True)]
    column_filters = [
        ForeignKeyFilter(Article.outlet_id, Outlet.name, foreign_model=Outlet, title="Издание"),
        StaticValuesFilter(Article.status, list(STATUS_LABELS.items()), title="Статус"),
    ]


class FeedRunAdmin(ModelView, model=FeedRun):
    name = "Сбор ленты"
    name_plural = "Журнал сборов"
    icon = "fa-solid fa-clock-rotate-left"
    can_create = can_edit = can_delete = False
    column_list = [
        FeedRun.started_at,
        FeedRun.feed,
        FeedRun.trigger,
        FeedRun.links_new,
        FeedRun.fetched_ok,
        FeedRun.failed,
        FeedRun.error,
    ]
    column_labels = {
        FeedRun.started_at: "Начало",
        FeedRun.feed: "Лента",
        FeedRun.trigger: "Запуск",
        FeedRun.links_new: "Новых",
        FeedRun.fetched_ok: "Загружено",
        FeedRun.failed: "Ошибок",
        FeedRun.error: "Ошибка",
    }
    column_formatters = {
        FeedRun.started_at: lambda m, a: _fmt_dt(m, "started_at"),
        FeedRun.trigger: lambda m, a: {"schedule": "По расписанию", "manual": "Кнопка"}.get(
            m.trigger, m.trigger
        ),
    }
    column_default_sort = [(FeedRun.started_at, True)]


class IngestView(BaseView):
    """Страница «Сбор»: общий выключатель сбора по расписанию и сводка по лентам."""

    name = "Сбор"
    icon = "fa-solid fa-power-off"
    session_maker: async_sessionmaker

    # Оба маршрута с identity="ingest": иначе SQLAdmin переименует пункт меню. Метод назван так,
    # чтобы регистрироваться после страницы (по алфавиту) — тогда ссылка меню ведёт на страницу.
    @expose("/ingest/collect", methods=["POST"], identity="ingest")
    async def run_collect(self, request: Request) -> Response:
        """Кнопка «Собрать сейчас»: ставит сбор ленты в очередь воркера."""
        from app.workers.app import enqueue_collect

        form = await request.form()
        feed_id = uuid.UUID(str(form["feed_id"]))
        queued = await enqueue_collect(feed_id, "manual")
        url = request.url_for("admin:view-ingest").include_query_params(
            msg="queued" if queued else "already", feed=str(feed_id)
        )
        return RedirectResponse(str(url), status_code=303)

    @expose("/ingest/reextract", methods=["POST"], identity="ingest")
    async def run_reextract(self, request: Request) -> Response:
        """Кнопка «Переизвлечь»: заново разобрать сохранённый HTML по текущим правилам ленты."""
        from app.workers.app import enqueue_reextract

        form = await request.form()
        feed_id = uuid.UUID(str(form["feed_id"]))
        queued = await enqueue_reextract(feed_id)
        url = request.url_for("admin:view-ingest").include_query_params(
            msg="reextract" if queued else "already", feed=str(feed_id)
        )
        return RedirectResponse(str(url), status_code=303)

    @expose("/ingest", methods=["GET", "POST"], identity="ingest")
    async def ingest(self, request: Request) -> Response:
        async with self.session_maker() as session:
            if request.method == "POST":
                form = await request.form()
                enabled = form.get("schedule_enabled") == "on"
                setting = await session.get(Setting, SCHEDULE_ENABLED)
                if setting is None:
                    session.add(Setting(key=SCHEDULE_ENABLED, value=enabled))
                else:
                    setting.value = enabled
                await session.commit()
                return RedirectResponse(str(request.url_for("admin:view-ingest")), status_code=303)

            setting = await session.get(Setting, SCHEDULE_ENABLED)
            enabled = bool(setting.value) if setting else False
            rows = (
                await session.execute(
                    select(Feed, Outlet)
                    .join(Outlet)
                    .order_by(Feed.mode, Outlet.name)  # «auto» раньше «manual»
                )
            ).all()
            articles = await session.scalar(select(func.count()).select_from(Article))
            # Последний сбор каждой ленты.
            last_runs = {
                run.feed_id: run
                for run in (
                    await session.scalars(
                        select(FeedRun)
                        .distinct(FeedRun.feed_id)
                        .order_by(FeedRun.feed_id, FeedRun.started_at.desc())
                    )
                ).all()
            }
            # Задачи сбора, которые ждут или выполняются прямо сейчас.
            pending = set(
                (
                    await session.scalars(
                        text(
                            "SELECT args->>'feed_id' FROM procrastinate_jobs "
                            "WHERE task_name IN ('collect_feed', 'reextract_feed') "
                            "AND status IN ('todo', 'doing')"
                        )
                    )
                ).all()
            )
            worker_alive = bool(
                await session.scalar(
                    text(
                        "SELECT count(*) FROM procrastinate_workers "
                        "WHERE last_heartbeat > now() - interval '1 minute'"
                    )
                )
            )

        feeds = [
            {
                "name": feed.name,
                "outlet": outlet.name,
                "outlet_active": outlet.is_active,
                "mode": MODE_LABELS.get(feed.mode, feed.mode),
                "auto": feed.mode == "auto",
                "poll_minutes": feed.poll_minutes,
                "last_success": feed.last_success_at,
                "last_error": feed.last_error,
                "edit_url": request.url_for("admin:edit", identity="feed", pk=str(feed.id)),
                "id": str(feed.id),
                "pending": str(feed.id) in pending,
                "last_run": last_runs.get(feed.id),
            }
            for feed, outlet in rows
        ]
        by_id = {f["id"]: f for f in feeds}
        message = None
        msg, fid = request.query_params.get("msg"), request.query_params.get("feed")
        # Сообщение показываем, пока сбор ещё в очереди; после него результат виден в таблице.
        if msg and fid in by_id and by_id[fid]["pending"]:
            name = by_id[fid]["name"]
            message = {
                "queued": f"Сбор «{name}» поставлен в очередь.",
                "reextract": f"Переизвлечение «{name}» поставлено в очередь.",
            }.get(msg, f"Задача для «{name}» уже в очереди.")
        return await self.templates.TemplateResponse(
            request,
            "ingest.html",
            {
                "enabled": enabled,
                "updated_at": setting.updated_at if setting else None,
                "feeds": feeds,
                "auto_count": sum(1 for f in feeds if f["auto"] and f["outlet_active"]),
                "articles": articles,
                "worker_alive": worker_alive,
                "message": message,
            },
        )


def setup_admin(app: FastAPI, engine: AsyncEngine) -> Admin:
    s = get_settings()
    admin = Admin(
        app,
        engine,
        title="Сюжеты — админка",
        authentication_backend=PasswordAuth(secret_key=s.admin_secret_key),
        templates_dir=str(TEMPLATES),
        i18n_config=I18nConfig(default_locale="ru"),
    )
    IngestView.session_maker = async_sessionmaker(engine, expire_on_commit=False)
    admin.add_view(IngestView)
    for view in (OutletAdmin, FeedAdmin, ArticleAdmin, FeedRunAdmin):
        admin.add_view(view)
    return admin
