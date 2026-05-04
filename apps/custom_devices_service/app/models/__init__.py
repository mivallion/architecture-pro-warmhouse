"""Models package for Custom Devices Service."""

from app.models.domain import CommandLog, CustomDeviceState
from app.models.dto import (
    AssignToHouseRequest,
    CommandResponse,
    CreateCustomDeviceRequest,
    CustomDeviceResponse,
    CustomDeviceStatusResponse,
    SendCommandRequest,
    UpdateCustomDeviceRequest,
)
from app.models.db import Base, CommandLogDB, CustomDeviceDB

__all__ = [
    "CustomDeviceState",
    "CommandLog",
    "CreateCustomDeviceRequest",
    "UpdateCustomDeviceRequest",
    "AssignToHouseRequest",
    "SendCommandRequest",
    "CommandResponse",
    "CustomDeviceResponse",
    "CustomDeviceStatusResponse",
    "Base",
    "CustomDeviceDB",
    "CommandLogDB",
]
