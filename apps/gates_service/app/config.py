"""Application configuration via Pydantic Settings."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Gates Service configuration with GATES_ env prefix."""

    model_config = SettingsConfigDict(
        env_prefix="GATES_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@127.0.0.1:5432/smarthome"
    NATS_URL: str = "nats://127.0.0.1:4222"
    NATS_COMMANDS_SUBJECT: str = "commands.gates"
    NATS_TELEMETRY_SUBJECT: str = "telemetry.gates"
    NATS_QUEUE_GROUP: str = "gates-service"
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    LOG_OUTPUT: str = "stdout"
    SERVICE_PORT: int = 8082
