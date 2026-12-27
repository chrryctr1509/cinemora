from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "CINEMORA"
    environment: str = "development"
    debug: bool = False
    log_level: str = "INFO"

    # Yanz film metadata (key is server-side only). Limits depend on the account's plan,
    # hence the long cache; expired entries are still served when the quota runs out.
    yanz_api_key: str = ""
    yanz_base_url: str = "https://www.yanzapi.my.id/api"
    yanz_timeout_seconds: float = 10.0
    yanz_cache_ttl_seconds: int = 43200

    # Database
    database_url: str = "mysql+pymysql://cinemora:cinemora@localhost:3306/cinemora"

    # Redis
    redis_url: str = "redis://localhost:6379/0"
    cache_path: str = ".cache/cache.db"  # used when Redis is down

    # Auth
    jwt_secret_key: str = Field(default="change-me", min_length=8)
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7

    # Admin page (/admin). Stays off until a password of at least 12 characters is set.
    admin_password: str = ""
    preroll_path: str = ".cache/preroll"  # ads and their uploaded files

    # CORS (comma separated)
    cors_origins: str = "http://localhost:3000"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
