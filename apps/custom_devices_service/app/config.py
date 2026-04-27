"""Application configuration via Pydantic Settings."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Custom Devices Service configuration with CUSTOM_DEVICES_ env prefix."""

    model_config = SettingsConfigDict(
        env_prefix="CUSTOM_DEVICES_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/smarthome"
    NATS_URL: str = "nats://localhost:4222"
    NATS_COMMANDS_SUBJECT: str = "commands.custom"
    NATS_TELEMETRY_SUBJECT: str = "telemetry.custom"
    NATS_QUEUE_GROUP: str = "custom-devices-service"
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    LOG_OUTPUT: str = "stdout"
    SERVICE_PORT: int = 8088
