"""Usecase interfaces for Cameras Service."""

from abc import ABC, abstractmethod

from datetime import datetime
from app.models.dto import CameraResponse, CameraStatusResponse, CommandResponse


class CameraManagementUsecase(ABC):
    """Use case for managing camera devices (CRUD)."""

    @abstractmethod
    async def create_device(
        self, user_id: str, house_id: str, name: str
    ) -> CameraResponse: ...

    @abstractmethod
    async def update_device(
        self, user_id: str, device_id: str, name: str | None
    ) -> CameraResponse: ...

    @abstractmethod
    async def delete_device(
        self, user_id: str, device_id: str
    ) -> None: ...

    @abstractmethod
    async def assign_to_house(
        self, user_id: str, device_id: str, house_id: str
    ) -> CameraResponse: ...


class CameraControlUsecase(ABC):
    """Use case for controlling camera devices (commands)."""

    @abstractmethod
    async def start_recording(
        self, user_id: str, device_id: str
    ) -> CommandResponse: ...

    @abstractmethod
    async def stop_recording(
        self, user_id: str, device_id: str
    ) -> CommandResponse: ...

    @abstractmethod
    async def get_status(
        self, user_id: str, device_id: str
    ) -> CameraStatusResponse: ...


class CameraQueryUsecase(ABC):
    """Use case for querying camera devices."""

    @abstractmethod
    async def list_by_house(
        self, user_id: str, house_id: str
    ) -> list[CameraResponse]: ...

    @abstractmethod
    async def get_telemetry(
        self,
        device_id: str,
        limit: int = 100,
        since: datetime | None = None,
    ) -> list[dict]:
        """Return recent telemetry events for a camera device."""
        ...
