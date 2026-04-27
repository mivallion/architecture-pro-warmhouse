"""Data Transfer Objects (DTOs) for API requests and responses."""

from datetime import datetime

from pydantic import BaseModel, Field


# ── Management ──────────────────────────────────────────────────────────

class CreateCameraRequest(BaseModel):
    """Request to create a new camera device."""

    house_id: str
    name: str


class UpdateCameraRequest(BaseModel):
    """Request to update an existing camera device."""

    name: str | None = None


class AssignToHouseRequest(BaseModel):
    """Request to assign a camera to a house."""

    house_id: str


class IntrospectRequest(BaseModel):
    """Request to introspect/refresh camera state."""

    device_id: str


# ── Control ─────────────────────────────────────────────────────────────

class CommandResponse(BaseModel):
    """Response for a camera control command."""

    device_id: str
    command: str
    status: str
    timestamp: datetime


# ── Query / Shared responses ────────────────────────────────────────────

class CameraResponse(BaseModel):
    """Full camera device response."""

    device_id: str
    user_id: str
    house_id: str
    name: str
    is_recording: bool
    stream_url: str | None
    last_command: str | None
    updated_at: datetime

    model_config = {"from_attributes": True}


class CameraStatusResponse(BaseModel):
    """Camera status response (eventually consistent)."""

    device_id: str
    house_id: str
    user_id: str
    is_recording: bool
    stream_url: str | None
    last_command: str | None
    updated_at: datetime

    model_config = {"from_attributes": True}


class TelemetryEventResponse(BaseModel):
    """Telemetry history event response."""

    device_id: str
    is_recording: bool | None = None
    stream_url: str | None = None
    recorded_at: datetime

    model_config = {"from_attributes": True}
