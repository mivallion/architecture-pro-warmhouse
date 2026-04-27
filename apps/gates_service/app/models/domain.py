"""Domain models for Gates Service."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass
class GateState:
    """Domain representation of a gate device state."""

    device_id: str
    user_id: str
    house_id: str
    name: str
    is_open: bool
    is_locked: bool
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
