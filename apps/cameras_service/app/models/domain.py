"""Domain models for Cameras Service."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass
class CameraState:
    """Domain representation of a camera device state."""

    device_id: str
    user_id: str
    house_id: str
    name: str
    is_recording: bool
    stream_url: str | None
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
