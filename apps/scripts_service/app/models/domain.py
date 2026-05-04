"""Domain models for Scripts Service."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass
class Script:
    """Domain representation of a user script."""

    script_id: str
    user_id: str
    house_id: str
    name: str
    content: str
    is_active: bool
    created_at: datetime
    updated_at: datetime


@dataclass
class ScriptExecutionLog:
    """Domain representation of a script execution log entry."""

    id: UUID
    script_id: str
    user_id: str
    house_id: str
    device_id: str | None
    action: str
    status: str
    executed_at: datetime
