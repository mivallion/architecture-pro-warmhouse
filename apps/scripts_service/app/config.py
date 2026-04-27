"""Application configuration via Pydantic Settings."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Scripts Service configuration with SCRIPTS_ env prefix."""

    model_config = SettingsConfigDict(
        env_prefix="SCRIPTS_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/smarthome"
    NATS_URL: str = "nats://localhost:4222"
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    LOG_OUTPUT: str = "stdout"
    SERVICE_PORT: int = 8091

    # Device service URLs for Worker HTTP calls
    GATES_SERVICE_URL: str = "http://gates-service:8082"
    LIGHT_SERVICE_URL: str = "http://light-service:8084"
    CAMERAS_SERVICE_URL: str = "http://cameras-service:8087"
    CUSTOM_DEVICES_SERVICE_URL: str = "http://custom-devices-service:8088"
