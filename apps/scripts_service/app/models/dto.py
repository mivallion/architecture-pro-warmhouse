"""Data Transfer Objects (DTOs) for API requests and responses."""

from datetime import datetime

from pydantic import BaseModel, Field


# ── Management ──────────────────────────────────────────────────────────


class CreateScriptRequest(BaseModel):
    """Request to create a new script."""

    house_id: str
    name: str
    content: str = Field(description="Script definition (condition + action)")
    is_active: bool = True


class UpdateScriptRequest(BaseModel):
    """Request to update an existing script."""

    name: str | None = None
    content: str | None = None


# ── Query / Shared responses ────────────────────────────────────────────


class ScriptResponse(BaseModel):
    """Full script response."""

    script_id: str
    user_id: str
    house_id: str
    name: str
    content: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
