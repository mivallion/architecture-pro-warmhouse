"""Data Transfer Objects (DTOs) for API requests and responses."""

from datetime import datetime

from pydantic import BaseModel, Field


# ── Management ──────────────────────────────────────────────────────────

class CreateLightRequest(BaseModel):
    """Request to create a new light device."""

    house_id: str
    name: str
    device_type: str = "light"


class UpdateLightRequest(BaseModel):
    """Request to update an existing light device."""

    name: str | None = None


class AssignToHouseRequest(BaseModel):
    """Request to assign a light to a house."""

    house_id: str


# ── Control ─────────────────────────────────────────────────────────────

class SetBrightnessRequest(BaseModel):
    """Request to set brightness level."""

    brightness: int | None = None


class CommandResponse(BaseModel):
    """Response for a light control command."""

    device_id: str
    command: str
    status: str
    timestamp: datetime


# ── Query / Shared responses ────────────────────────────────────────────

class LightResponse(BaseModel):
    """Full light device response."""

    device_id: str
    user_id: str
    house_id: str
    name: str
    is_on: bool
    brightness: int
    last_command: str | None
    updated_at: datetime

    model_config = {"from_attributes": True}


class LightStatusResponse(BaseModel):
    """Light status response (eventually consistent)."""

    device_id: str
    house_id: str
    user_id: str
    is_on: bool
    brightness: int
    last_command: str | None
    updated_at: datetime

    model_config = {"from_attributes": True}


class TelemetryEventResponse(BaseModel):
    """Telemetry history event response."""

    device_id: str
    is_on: bool | None = None
    brightness: int | None = None
    recorded_at: datetime

    model_config = {"from_attributes": True}
