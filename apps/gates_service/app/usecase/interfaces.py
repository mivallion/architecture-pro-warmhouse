"""Usecase interfaces for Gates Service."""

from abc import ABC, abstractmethod

from datetime import datetime
from app.models.dto import CommandResponse, GateResponse, GateStatusResponse
from app.models.domain import GateState


class GateManagementUsecase(ABC):
    """Use case for managing gate devices (CRUD)."""

    @abstractmethod
    async def create_device(
        self, user_id: str, house_id: str, name: str, device_type: str
    ) -> GateResponse: ...

    @abstractmethod
    async def update_device(
        self, user_id: str, device_id: str, name: str | None
    ) -> GateResponse: ...

    @abstractmethod
    async def delete_device(
        self, user_id: str, device_id: str
    ) -> None: ...

    @abstractmethod
    async def assign_to_house(
        self, user_id: str, device_id: str, house_id: str
    ) -> GateResponse: ...


class GateControlUsecase(ABC):
    """Use case for controlling gate devices (commands)."""

    @abstractmethod
    async def open(
        self, user_id: str, device_id: str, force: bool
    ) -> CommandResponse: ...

    @abstractmethod
    async def close(
        self, user_id: str, device_id: str
    ) -> CommandResponse: ...

    @abstractmethod
    async def lock(
        self, user_id: str, device_id: str
    ) -> CommandResponse: ...

    @abstractmethod
    async def unlock(
        self, user_id: str, device_id: str
    ) -> CommandResponse: ...

    @abstractmethod
    async def get_status(
        self, user_id: str, device_id: str
    ) -> GateStatusResponse: ...


class GateQueryUsecase(ABC):
    """Use case for querying gate devices."""

    @abstractmethod
    async def list_by_house(
        self, user_id: str, house_id: str
    ) -> list[GateResponse]: ...

    @abstractmethod
    async def get_telemetry(
        self,
        device_id: str,
        limit: int = 100,
        since: datetime | None = None,
    ) -> list[dict]:
        """Return recent telemetry events for a gate device."""
        ...
