"""Repository interface for Gates Service."""

from datetime import datetime
from abc import ABC, abstractmethod

from app.models.domain import CommandLog, GateState


class DeviceNotFoundError(Exception):
    """Raised when a gate device is not found."""

    def __init__(self, device_id: str) -> None:
        super().__init__(f"Device with id '{device_id}' not found")
        self.device_id = device_id


class GatesRepository(ABC):
    """Abstract repository for gate device persistence."""

    @abstractmethod
    async def create_device(self, device: GateState) -> GateState:
        """Create a new gate device."""
        ...

    @abstractmethod
    async def update_device(self, device: GateState) -> GateState:
        """Update an existing gate device."""
        ...

    @abstractmethod
    async def delete_device(self, user_id: str, device_id: str) -> None:
        """Delete a gate device by user and device ID."""
        ...

    @abstractmethod
    async def assign_to_house(
        self, user_id: str, device_id: str, house_id: str
    ) -> GateState:
        """Assign a gate device to a house."""
        ...

    @abstractmethod
    async def get_state(self, device_id: str) -> GateState | None:
        """Get current state of a gate device."""
        ...

    @abstractmethod
    async def list_by_house(
        self, user_id: str, house_id: str
    ) -> list[GateState]:
        """List all gate devices belonging to a house."""
        ...

    @abstractmethod
    async def list_by_user(self, user_id: str) -> list[GateState]:
        """List all gate devices belonging to a user."""
        ...

    @abstractmethod
    async def update_state(
        self,
        device_id: str,
        is_open: bool,
        is_locked: bool,
        last_command: str | None,
    ) -> None:
        """Update the state of a gate device (from telemetry)."""
        ...

    @abstractmethod
    async def save_command_log(self, cmd: CommandLog) -> None:
        """Save a command log entry."""
        ...

    @abstractmethod
    async def record_telemetry(
        self,
        device_id: str,
        is_open: bool,
        is_locked: bool,
    ) -> None:
        """Record a telemetry event into the history table."""
        ...

    @abstractmethod
    async def get_telemetry_history(
        self,
        device_id: str,
        limit: int = 100,
        since: datetime | None = None,
    ) -> list[dict]:
        """Return recent telemetry events for a device."""
        ...
