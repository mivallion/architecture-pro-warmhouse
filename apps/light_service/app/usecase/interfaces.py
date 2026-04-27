"""Usecase interfaces for Light Service."""

from abc import ABC, abstractmethod

from datetime import datetime
from app.models.dto import CommandResponse, LightResponse, LightStatusResponse
from app.models.domain import LightState


class LightManagementUsecase(ABC):
    """Use case for managing light devices (CRUD)."""

    @abstractmethod
    async def create_device(
        self, user_id: str, house_id: str, name: str, device_type: str
    ) -> LightResponse: ...

    @abstractmethod
    async def update_device(
        self, user_id: str, device_id: str, name: str | None
    ) -> LightResponse: ...

    @abstractmethod
    async def delete_device(
        self, user_id: str, device_id: str
    ) -> None: ...

    @abstractmethod
    async def assign_to_house(
        self, user_id: str, device_id: str, house_id: str
    ) -> LightResponse: ...


class LightControlUsecase(ABC):
    """Use case for controlling light devices (commands)."""

    @abstractmethod
    async def turn_on(
        self, user_id: str, device_id: str, brightness: int | None
    ) -> CommandResponse: ...

    @abstractmethod
    async def turn_off(
        self, user_id: str, device_id: str
    ) -> CommandResponse: ...

    @abstractmethod
    async def set_brightness(
        self, user_id: str, device_id: str, brightness: int
    ) -> CommandResponse: ...

    @abstractmethod
    async def get_status(
        self, user_id: str, device_id: str
    ) -> LightStatusResponse: ...


class LightQueryUsecase(ABC):
    """Use case for querying light devices."""

    @abstractmethod
    async def list_by_house(
        self, user_id: str, house_id: str
    ) -> list[LightResponse]: ...

    @abstractmethod
    async def get_telemetry(
        self,
        device_id: str,
        limit: int = 100,
        since: datetime | None = None,
    ) -> list[dict]:
        """Return recent telemetry events for a light device."""
        ...
