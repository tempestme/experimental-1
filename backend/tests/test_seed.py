from sqlalchemy import func, select

from app.db.models import SCHEDULE_ENABLED, Feed, Outlet, Setting
from app.seed import seed


def test_seed_creates_eight_outlets_with_schedule_off(db):
    assert seed(db) == {"outlets": 8, "feeds": 8, "settings": 1, "rules_updated": 0}
    assert db.scalar(select(func.count()).select_from(Outlet)) == 8
    assert db.get(Setting, SCHEDULE_ENABLED).value is False
    svtv = db.scalar(select(Feed).join(Outlet).where(Outlet.slug == "svtv"))
    assert svtv.mode == "manual"
    doxa = db.scalar(select(Feed).join(Outlet).where(Outlet.slug == "doxa"))
    assert doxa.kind == "html_list" and doxa.config["sort_by_url_date"] is True


def test_seed_is_idempotent_and_keeps_admin_changes(db):
    seed(db)
    feed = db.scalar(select(Feed).join(Outlet).where(Outlet.slug == "meduza"))
    feed.mode, feed.poll_minutes = "manual", 60
    db.get(Setting, SCHEDULE_ENABLED).value = True
    db.commit()

    feed.config = {"old": "rules"}
    db.commit()
    assert seed(db) == {"outlets": 0, "feeds": 0, "settings": 0, "rules_updated": 1}
    db.expire_all()
    feed = db.scalar(select(Feed).join(Outlet).where(Outlet.slug == "meduza"))
    assert (feed.mode, feed.poll_minutes) == ("manual", 60)
    assert "exclude_url_patterns" in feed.config  # правила вернулись из кода
    assert db.get(Setting, SCHEDULE_ENABLED).value is True
