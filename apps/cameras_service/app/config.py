"""Application configuration via Pydantic Settings."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Cameras Service configuration with CAMERAS_ env prefix."""

    model_config = SettingsConfigDict(
        env_prefix="CAMERAS_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@postgres:5432/smarthome"
    NATS_URL: str = "nats://nats:4222"
    NATS_COMMANDS_SUBJECT: str = "commands.cameras"
    NATS_TELEMETRY_SUBJECT: str = "telemetry.cameras"
    NATS_QUEUE_GROUP: str = "cameras-service"
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    LOG_OUTPUT: str = "stdout"
    SERVICE_PORT: int = 8087
