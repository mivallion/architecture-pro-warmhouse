"""Domain models for Custom Devices Service."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass
class CustomDeviceState:
    """Domain representation of a custom device state."""

    device_id: str
    user_id: str
    house_id: str
    name: str
    protocol: str
    state: str
    last_command: str | None
    updated_at: datetime


@dataclass
class CommandLog:
    """Domain representation of a command log entry."""

    id: UUID
    device_id: str
    user_id: str
    house_id: str
    command: str
    status: str
    created_at: datetime
