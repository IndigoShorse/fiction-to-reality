from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, SecretStr, field_validator


class Settings(BaseSettings):
    app_name: str = "F2R API"
    app_env: str = "development"
    database_url: str = "sqlite:///./data/f2r.db"
    jwt_secret_key: SecretStr
    jwt_access_ttl_minutes: int = Field(default=15, gt=0)
    auth_session_ttl_days: int = Field(default=30, gt=0)
    auth_cookie_secure: bool = True

    @field_validator("jwt_secret_key")
    @classmethod
    def validate_jwt_secret(cls, value: SecretStr) -> SecretStr:
        secret = value.get_secret_value()
        if len(secret) < 32 or secret == "replace-with-a-long-random-secret":
            raise ValueError("JWT_SECRET_KEY must be a unique random secret of at least 32 characters")
        return value

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
