from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings,SettingsConfigDict

class DbSetting(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    host: str = "localhost"                        # plain string with a default
    mode: Literal["read", "write"] = "read"        # only these two values allowed
    echo_sql: bool = False   

@lru_cache
def get_db_settings() -> DbSetting:
    return DbSetting()