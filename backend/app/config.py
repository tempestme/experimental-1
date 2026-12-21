from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Настройки из переменных окружения и файла .env в корне репозитория."""

    model_config = SettingsConfigDict(
        env_file=("../.env", ".env"), env_file_encoding="utf-8", extra="ignore"
    )

    # Обычная строка Postgres: postgresql://user:password@host:port/db
    # Для Supabase — Session pooler (порт 5432), не Transaction pooler (6543).
    database_url: str = "postgresql://postgres@localhost:5432/news"

    # Вход в админку (/admin). Пока пароль не задан, войти нельзя.
    admin_username: str = "admin"
    admin_password: str = ""
    # Ключ для подписи cookie сессии админки — длинная случайная строка.
    admin_secret_key: str = "dev-only-change-me"

    @property
    def sqlalchemy_url(self) -> str:
        """Та же строка, но с драйвером psycopg 3 для SQLAlchemy."""
        url = self.database_url
        for prefix in ("postgresql://", "postgres://"):
            if url.startswith(prefix):
                return "postgresql+psycopg://" + url[len(prefix) :]
        return url


@lru_cache
def get_settings() -> Settings:
    return Settings()
