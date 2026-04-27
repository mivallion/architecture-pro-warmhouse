"""Routers package for Auth Service."""

from app.routers.auth import router as auth_router
from app.routers.modules import router as modules_router
from app.routers.users import router as users_router
from app.routers.users import router as users_router

__all__ = ["auth_router", "modules_router", "users_router"]
