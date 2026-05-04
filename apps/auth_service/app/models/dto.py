"""Data Transfer Objects (DTOs) for API requests and responses."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    """Request to authenticate with email and password."""

    email: str
    password: str


class RefreshRequest(BaseModel):
    """Request to refresh an access token."""

    refresh_token: str


class TokenResponse(BaseModel):
    """Response containing access and refresh tokens."""

    access_token: str
    refresh_token: str
    expires_in: int


class IntrospectRequest(BaseModel):
    """Request to validate a token (used by API Gateway)."""

    token: str


class IntrospectResponse(BaseModel):
    """Response indicating whether a token is valid."""

    active: bool
    user_id: str | None = None
    email: str | None = None


class UserProfile(BaseModel):
    """Public user profile."""

    id: UUID
    email: str
    name: str
    created_at: datetime

    model_config = {"from_attributes": True}


class House(BaseModel):
    """House response."""

    id: UUID
    owner_id: UUID
    name: str
    address: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class CreateHouseRequest(BaseModel):
    """Request to create a new house."""

    name: str
    address: str | None = None


class Error(BaseModel):
    """Standard error response."""

    detail: str


class RegisterRequest(BaseModel):
    """Request to self-register a new user."""

    email: str
    password: str
    name: str


class ModuleType(BaseModel):
    """Available module type in the catalog."""

    module_type: str
    name: str
    description: str
    icon: str

    model_config = {"from_attributes": True}


class ModuleCatalogResponse(BaseModel):
    """Response listing all available module types."""

    modules: list[ModuleType]


class ActivateModuleRequest(BaseModel):
    """Request to activate a module for a house."""

    module_type: str


class HouseModule(BaseModel):
    """Active module for a house."""

    id: UUID
    house_id: UUID
    module_type: str
    is_active: bool
    activated_at: datetime

    model_config = {"from_attributes": True}
