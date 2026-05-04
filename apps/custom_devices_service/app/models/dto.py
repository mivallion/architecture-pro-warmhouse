"""Data Transfer Objects (DTOs) for API requests and responses."""

from datetime import datetime

from pydantic import BaseModel, Field


# ── Management ──────────────────────────────────────────────────────────

class CreateCustomDeviceRequest(BaseModel):
    """Request to create a new custom device."""

    house_id: str
    name: str
    protocol: str


class UpdateCustomDeviceRequest(BaseModel):
    """Request to update an existing custom device."""

    name: str | None = None


class AssignToHouseRequest(BaseModel):
    """Request to assign a custom device to a house."""

    house_id: str


# ── Control ─────────────────────────────────────────────────────────────

class SendCommandRequest(BaseModel):
    """Request to send a generic command to a custom device."""

    command: str
    params: dict = Field(default_factory=dict)


class CommandResponse(BaseModel):
    """Response for a custom device control command."""

    device_id: str
    command: str
    status: str
    timestamp: datetime


# ── Query / Shared responses ────────────────────────────────────────────

class CustomDeviceResponse(BaseModel):
    """Full custom device response."""

    device_id: str
    user_id: str
    house_id: str
    name: str
    protocol: str
    state: str
    last_command: str | None
    updated_at: datetime

    model_config = {"from_attributes": True}


class CustomDeviceStatusResponse(BaseModel):
    """Custom device status response (eventually consistent)."""

    device_id: str
    house_id: str
    user_id: str
    protocol: str
    state: str
    last_command: str | None
    updated_at: datetime

    model_config = {"from_attributes": True}


class TelemetryEventResponse(BaseModel):
    """Telemetry history event response."""

    device_id: str
    state: str | None = None
    recorded_at: datetime

    model_config = {"from_attributes": True}
