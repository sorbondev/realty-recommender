"""Конфигурация приложения.

Параметры читаются из переменных окружения (файл .env) с помощью
pydantic-settings. Такой подход отделяет настройки от кода и позволяет
менять окружение (dev / prod / тесты) без правки исходников.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # По умолчанию используется SQLite — приложение поднимается без внешних
    # зависимостей. В Docker Compose переменная переопределяется на PostgreSQL.
    database_url: str = "sqlite:///./realty.db"

    yandex_maps_api_key: str = ""

    recommender_min_interactions: int = 2
    recommender_top_k: int = 10

    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]


settings = Settings()
