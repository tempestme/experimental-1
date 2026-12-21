from httpx import ASGITransport, AsyncClient

from app.db.models import SCHEDULE_ENABLED, Setting
from app.main import app
from app.seed import seed


def client() -> AsyncClient:
    return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")


async def login(c: AsyncClient, password: str = "test-password") -> None:
    await c.post("/admin/login", data={"username": "admin", "password": password})


async def test_admin_requires_login(db):
    async with client() as c:
        r = await c.get("/admin/ingest")
    assert r.status_code == 302 and "/admin/login" in r.headers["location"]


async def test_wrong_password_is_rejected(db):
    async with client() as c:
        await login(c, "wrong")
        r = await c.get("/admin/ingest")
    assert r.status_code == 302


async def test_schedule_is_off_by_default_and_toggles(db):
    seed(db)
    async with client() as c:
        await login(c)
        r = await c.get("/admin/ingest")
        assert r.status_code == 200
        assert "Выключен" in r.text and "Медуза" in r.text and "SVTV" in r.text

        r = await c.post("/admin/ingest", data={"schedule_enabled": "on"})
        assert r.status_code == 303
        db.expire_all()
        assert db.get(Setting, SCHEDULE_ENABLED).value is True
        assert "Включён" in (await c.get("/admin/ingest")).text

        await c.post("/admin/ingest", data={})  # снятая галочка не отправляется
        db.expire_all()
        assert db.get(Setting, SCHEDULE_ENABLED).value is False


async def test_model_pages_open(db):
    seed(db)
    async with client() as c:
        await login(c)
        for path in ("outlet", "feed", "article", "feed-run"):
            r = await c.get(f"/admin/{path}/list")
            assert r.status_code == 200, (path, r.status_code)
        assert "Коммерсантъ" in (await c.get("/admin/outlet/list")).text


async def test_feed_mode_and_interval_are_saved_from_form(db):
    from sqlalchemy import select

    from app.db.models import Feed, Outlet

    seed(db)
    feed = db.scalar(select(Feed).join(Outlet).where(Outlet.slug == "meduza"))
    form = {
        "outlet": str(feed.outlet_id),
        "name": feed.name,
        "kind": "rss",
        "url": feed.url,
        "mode": "manual",
        "poll_minutes": "45",
        "save": "Save",
    }
    async with client() as c:
        await login(c)
        r = await c.post(f"/admin/feed/edit/{feed.id}", data=form)
        assert r.status_code in (302, 303), r.text[:500]
        r = await c.post(f"/admin/feed/edit/{feed.id}", data={**form, "poll_minutes": "1"})
        assert r.status_code == 400 or "Не чаще раза в 5 минут" in r.text
    db.expire_all()
    feed = db.get(Feed, feed.id)
    assert (feed.mode, feed.poll_minutes) == ("manual", 45)


async def test_collect_button_enqueues_one_job_per_feed(db):
    from sqlalchemy import select, text

    from app.db.models import Feed, Outlet

    seed(db)
    feed = db.scalar(select(Feed).join(Outlet).where(Outlet.slug == "kommersant"))
    async with client() as c:
        await login(c)
        r = await c.post("/admin/ingest/collect", data={"feed_id": str(feed.id)})
        assert r.status_code == 303 and "msg=queued" in r.headers["location"]
        r = await c.post("/admin/ingest/collect", data={"feed_id": str(feed.id)})
        assert "msg=already" in r.headers["location"]
        page = (await c.get(r.headers["location"])).text
    assert "уже в очереди" in page and "в очереди / идёт" in page
    assert "Коммерсантъ — новости" in page and "Коммерсантъ — Коммерсантъ" not in page
    assert "Воркер не запущен" in page  # в тестах воркера нет
    jobs = db.execute(
        text(
            "SELECT args->>'feed_id', status FROM procrastinate_jobs WHERE task_name='collect_feed'"
        )
    ).all()
    assert jobs == [(str(feed.id), "todo")]
