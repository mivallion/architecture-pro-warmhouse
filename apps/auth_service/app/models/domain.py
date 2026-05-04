"""Domain models for Auth Service."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass
class User:
    """Domain representation of a user."""

    id: UUID
    email: str
    password_hash: str
    name: str
    created_at: datetime


@dataclass
class House:
    """Domain representation of a house."""

    id: UUID
    owner_id: UUID
    name: str
    address: str | None
    created_at: datetime


@dataclass
class RefreshToken:
    """Domain representation of a refresh token."""

    hash: str
    user_id: UUID
    expires_at: datetime
    created_at: datetime


@dataclass
class HouseModule:
    """Domain representation of an active house module."""

    id: UUID
    house_id: UUID
    module_type: str
    is_active: bool
    activated_at: datetime
