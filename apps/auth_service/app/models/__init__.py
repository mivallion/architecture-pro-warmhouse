"""Models package for Auth Service."""

from app.models.domain import House, HouseModule, RefreshToken, User
from app.models.dto import (
    ActivateModuleRequest,
    CreateHouseRequest,
    Error,
    HouseModule,
    IntrospectRequest,
    IntrospectResponse,
    LoginRequest,
    ModuleCatalogResponse,
    ModuleType,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
    UserProfile,
)
from app.models.db import Base, HouseDB, HouseModuleDB, RefreshTokenDB, UserDB

__all__ = [
    "User",
    "House",
    "RefreshToken",
    "LoginRequest",
    "RefreshRequest",
    "TokenResponse",
    "IntrospectRequest",
    "IntrospectResponse",
    "UserProfile",
    "CreateHouseRequest",
    "Error",
    "Base",
    "UserDB",
    "HouseDB",
    "RefreshTokenDB",
    "HouseModule",
    "ActivateModuleRequest",
    "ModuleType",
    "ModuleCatalogResponse",
    "RegisterRequest",
    "HouseModuleDB",
]
