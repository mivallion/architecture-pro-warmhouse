"""Data Transfer Objects (DTOs) for API requests and responses."""

from datetime import datetime

from pydantic import BaseModel, Field


# ── Management ──────────────────────────────────────────────────────────

class CreateGateRequest(BaseModel):
    """Request to create a new gate device."""

    house_id: str
    name: str
    device_type: str = "gate"


class UpdateGateRequest(BaseModel):
    """Request to update an existing gate device."""

    name: str | None = None


class AssignToHouseRequest(BaseModel):
    """Request to assign a gate to a house."""

    house_id: str


# ── Control ─────────────────────────────────────────────────────────────

class OpenGateRequest(BaseModel):
    """Request to open a gate with optional force flag."""

    force: bool = False


class CommandResponse(BaseModel):
    """Response for a gate control command."""

    device_id: str
    command: str
    status: str
    timestamp: datetime


# ── Query / Shared responses ────────────────────────────────────────────

class GateResponse(BaseModel):
    """Full gate device response."""

    device_id: str
    user_id: str
    house_id: str
    name: str
    is_open: bool
    is_locked: bool
    last_command: str | None
    updated_at: datetime

    model_config = {"from_attributes": True}


class GateStatusResponse(BaseModel):
    """Gate status response (eventually consistent)."""

    device_id: str
    house_id: str
    user_id: str
    is_open: bool
    is_locked: bool
    last_command: str | None
    updated_at: datetime

    model_config = {"from_attributes": True}


class TelemetryEventResponse(BaseModel):
    """Telemetry history event response."""

    device_id: str
    is_open: bool | None = None
    is_locked: bool | None = None
    recorded_at: datetime

    model_config = {"from_attributes": True}
