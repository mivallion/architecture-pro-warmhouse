"""Usecase interfaces for Custom Devices Service."""

from abc import ABC, abstractmethod

from datetime import datetime
from app.models.dto import CommandResponse, CustomDeviceResponse, CustomDeviceStatusResponse


class CustomDeviceManagementUsecase(ABC):
    """Use case for managing custom devices (CRUD)."""

    @abstractmethod
    async def create_device(
        self, user_id: str, house_id: str, name: str, protocol: str
    ) -> CustomDeviceResponse: ...

    @abstractmethod
    async def update_device(
        self, user_id: str, device_id: str, name: str | None
    ) -> CustomDeviceResponse: ...

    @abstractmethod
    async def delete_device(
        self, user_id: str, device_id: str
    ) -> None: ...

    @abstractmethod
    async def assign_to_house(
        self, user_id: str, device_id: str, house_id: str
    ) -> CustomDeviceResponse: ...


class CustomDeviceControlUsecase(ABC):
    """Use case for controlling custom devices (generic commands)."""

    @abstractmethod
    async def send_command(
        self, user_id: str, device_id: str, command: str, params: dict
    ) -> CommandResponse: ...

    @abstractmethod
    async def get_status(
        self, user_id: str, device_id: str
    ) -> CustomDeviceStatusResponse: ...


class CustomDeviceQueryUsecase(ABC):
    """Use case for querying custom devices."""

    @abstractmethod
    async def list_by_house(
        self, user_id: str, house_id: str
    ) -> list[CustomDeviceResponse]: ...

    @abstractmethod
    async def get_telemetry(
        self,
        device_id: str,
        limit: int = 100,
        since: datetime | None = None,
    ) -> list[dict]:
        """Return recent telemetry events for a custom device."""
        ...
