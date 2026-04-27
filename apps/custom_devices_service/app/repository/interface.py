"""Repository interface for Custom Devices Service."""

from abc import ABC, abstractmethod
from datetime import datetime

from app.models.domain import CommandLog, CustomDeviceState


class DeviceNotFoundError(Exception):
    """Raised when a custom device is not found."""

    def __init__(self, device_id: str) -> None:
        super().__init__(f"Device with id '{device_id}' not found")
        self.device_id = device_id


class CustomDevicesRepository(ABC):
    """Abstract repository for custom device persistence."""

    @abstractmethod
    async def create_device(self, device: CustomDeviceState) -> CustomDeviceState:
        """Create a new custom device."""
        ...

    @abstractmethod
    async def update_device(self, device: CustomDeviceState) -> CustomDeviceState:
        """Update an existing custom device."""
        ...

    @abstractmethod
    async def delete_device(self, user_id: str, device_id: str) -> None:
        """Delete a custom device by user and device ID."""
        ...

    @abstractmethod
    async def assign_to_house(
        self, user_id: str, device_id: str, house_id: str
    ) -> CustomDeviceState:
        """Assign a custom device to a house."""
        ...

    @abstractmethod
    async def get_state(self, device_id: str) -> CustomDeviceState | None:
        """Get current state of a custom device."""
        ...

    @abstractmethod
    async def list_by_house(
        self, user_id: str, house_id: str
    ) -> list[CustomDeviceState]:
        """List all custom devices belonging to a house."""
        ...

    @abstractmethod
    async def list_by_user(self, user_id: str) -> list[CustomDeviceState]:
        """List all custom devices belonging to a user."""
        ...

    @abstractmethod
    async def update_state(
        self,
        device_id: str,
        state: str,
        last_command: str | None,
    ) -> None:
        """Update the state of a custom device (from telemetry)."""
        ...

    @abstractmethod
    async def save_command_log(self, cmd: CommandLog) -> None:
        """Save a command log entry."""
        ...

    @abstractmethod
    async def record_telemetry(
        self,
        device_id: str,
        state: str,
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
