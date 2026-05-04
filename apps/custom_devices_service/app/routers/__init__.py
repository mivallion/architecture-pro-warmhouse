"""Routers package for Custom Devices Service."""

from app.routers.control import router as control_router
from app.routers.management import router as management_router
from app.routers.query import router as query_router

__all__ = ["management_router", "control_router", "query_router"]
