from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="APP_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Pengunie Health"
    environment: Literal["dev", "test", "prod"] = "dev"
    debug: bool = False
    secret_key: SecretStr
    api_prefix: str = "/api"
    database_url: str | None = None


@lru_cache
def get_settings() -> Settings:
    return Settings()
