from app.config import Settings


def test_plain_postgres_url_gets_psycopg_driver() -> None:
    settings = Settings(database_url="postgresql://u:p@host:5432/db")
    assert settings.sqlalchemy_url == "postgresql+psycopg://u:p@host:5432/db"


def test_short_postgres_scheme_is_supported() -> None:
    settings = Settings(database_url="postgres://u:p@host/db")
    assert settings.sqlalchemy_url == "postgresql+psycopg://u:p@host/db"
