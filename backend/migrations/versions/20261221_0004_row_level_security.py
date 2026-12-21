"""Включить Row Level Security на всех таблицах

Revision ID: 0004
Revises: 0003
Create Date: 2026-12-21

Supabase открывает таблицы схемы public через свой Data API (REST) для ролей anon и
authenticated. Мы этот API не используем: бэкенд подключается к базе напрямую как владелец
таблиц, а владелец RLS не подчиняется. Включённый RLS без политик закрывает Data API
полностью и не мешает бэкенду. Тест tests/test_rls.py следит, чтобы новые таблицы
тоже были закрыты.
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0004"
down_revision: str | None = "0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_ALL_PUBLIC_TABLES = """
    SELECT format('%I.%I', schemaname, tablename) AS t
    FROM pg_tables WHERE schemaname = 'public'
"""


def upgrade() -> None:
    op.execute(
        f"""
        DO $$
        DECLARE r record;
        BEGIN
            FOR r IN {_ALL_PUBLIC_TABLES} LOOP
                EXECUTE format('ALTER TABLE %s ENABLE ROW LEVEL SECURITY', r.t);
            END LOOP;
        END $$;
        """
    )


def downgrade() -> None:
    op.execute(
        f"""
        DO $$
        DECLARE r record;
        BEGIN
            FOR r IN {_ALL_PUBLIC_TABLES} LOOP
                EXECUTE format('ALTER TABLE %s DISABLE ROW LEVEL SECURITY', r.t);
            END LOOP;
        END $$;
        """
    )
