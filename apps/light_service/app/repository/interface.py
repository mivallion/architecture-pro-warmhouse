"""Repository interface for Light Service."""

from abc import ABC, abstractmethod
from datetime import datetime

from app.models.domain import CommandLog, LightState


class DeviceNotFoundError(Exception):
    """Raised when a light device is not found."""

    def __init__(self, device_id: str) -> None:
        super().__init__(f"Device with id '{device_id}' not found")
        self.device_id = device_id


class LightRepository(ABC):
    """Abstract repository for light device persistence."""

    @abstractmethod
    async def create_device(self, device: LightState) -> LightState:
        """Create a new light device."""
        ...

    @abstractmethod
    async def update_device(self, device: LightState) -> LightState:
        """Update an existing light device."""
        ...

    @abstractmethod
    async def delete_device(self, user_id: str, device_id: str) -> None:
        """Delete a light device by user and device ID."""
        ...

    @abstractmethod
    async def assign_to_house(
        self, user_id: str, device_id: str, house_id: str
    ) -> LightState:
        """Assign a light device to a house."""
        ...

    @abstractmethod
    async def get_state(self, device_id: str) -> LightState | None:
        """Get current state of a light device."""
        ...

    @abstractmethod
    async def list_by_house(
        self, user_id: str, house_id: str
    ) -> list[LightState]:
        """List all light devices belonging to a house."""
        ...

    @abstractmethod
    async def list_by_user(self, user_id: str) -> list[LightState]:
        """List all light devices belonging to a user."""
        ...

    @abstractmethod
    async def update_state(
        self,
        device_id: str,
        is_on: bool,
        brightness: int,
        last_command: str | None,
    ) -> None:
        """Update the state of a light device (from telemetry)."""
        ...

    @abstractmethod
    async def save_command_log(self, cmd: CommandLog) -> None:
        """Save a command log entry."""
        ...

    @abstractmethod
    async def record_telemetry(
        self,
        device_id: str,
        is_on: bool,
        brightness: int,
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
