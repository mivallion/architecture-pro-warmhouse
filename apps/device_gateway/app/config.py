"""Application configuration via Pydantic Settings."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Device Gateway configuration with GATEWAY_ env prefix."""

    model_config = SettingsConfigDict(
        env_prefix="GATEWAY_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    NATS_URL: str = "nats://localhost:4222"
    MOCK_API_URL: str = "http://mock-device-apis:8090"
    NATS_SUBJECT: str = "commands.>"
    NATS_QUEUE_GROUP: str = "device-gateway"
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    LOG_OUTPUT: str = "stdout"
    SERVICE_PORT: int = 8086
