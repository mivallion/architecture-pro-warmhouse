"""Application configuration via Pydantic Settings."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Telemetry Poller configuration with POLLER_ env prefix."""

    model_config = SettingsConfigDict(
        env_prefix="POLLER_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    NATS_URL: str = "nats://localhost:4222"
    MOCK_API_URL: str = "http://mock-device-apis:8090"
    POLL_INTERVAL_SECONDS: int = 5
    DEVICE_IDS: str = "gate-001,gate-002,light-001,light-002"
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    LOG_OUTPUT: str = "stdout"
    SERVICE_PORT: int = 8085
