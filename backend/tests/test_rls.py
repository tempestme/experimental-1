"""Все таблицы схемы public должны быть закрыты RLS (см. миграцию 0004).

Если тест упал после новой миграции — включите в ней RLS для новой таблицы:
    op.execute("ALTER TABLE <таблица> ENABLE ROW LEVEL SECURITY")
"""

from sqlalchemy import text


def test_every_public_table_has_rls(db):
    open_tables = db.scalars(
        text(
            "SELECT c.relname FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
            "WHERE n.nspname = 'public' AND c.relkind = 'r' AND NOT c.relrowsecurity"
        )
    ).all()
    assert open_tables == [], f"Таблицы без RLS: {open_tables}"


def test_backend_still_reads_and_writes_with_rls(db):
    from app.seed import seed

    # Бэкенд — владелец таблиц, RLS на него не действует.
    assert seed(db)["outlets"] == 8
