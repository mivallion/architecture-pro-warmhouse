"""Routers package for Scripts Service."""

from app.routers.management import router as management_router
from app.routers.query import router as query_router

__all__ = ["management_router", "query_router"]
