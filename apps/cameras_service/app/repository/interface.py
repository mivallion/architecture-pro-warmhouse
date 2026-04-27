"""Repository interface for Cameras Service."""

from abc import ABC, abstractmethod
from datetime import datetime

from app.models.domain import CameraState, CommandLog


class DeviceNotFoundError(Exception):
    """Raised when a camera device is not found."""

    def __init__(self, device_id: str) -> None:
        super().__init__(f"Device with id '{device_id}' not found")
        self.device_id = device_id


class CamerasRepository(ABC):
    """Abstract repository for camera device persistence."""

    @abstractmethod
    async def create_device(self, device: CameraState) -> CameraState:
        """Create a new camera device."""
        ...

    @abstractmethod
    async def update_device(self, device: CameraState) -> CameraState:
        """Update an existing camera device."""
        ...

    @abstractmethod
    async def delete_device(self, user_id: str, device_id: str) -> None:
        """Delete a camera device by user and device ID."""
        ...

    @abstractmethod
    async def assign_to_house(
        self, user_id: str, device_id: str, house_id: str
    ) -> CameraState:
        """Assign a camera device to a house."""
        ...

    @abstractmethod
    async def get_state(self, device_id: str) -> CameraState | None:
        """Get current state of a camera device."""
        ...

    @abstractmethod
    async def list_by_house(
        self, user_id: str, house_id: str
    ) -> list[CameraState]:
        """List all camera devices belonging to a house."""
        ...

    @abstractmethod
    async def list_by_user(self, user_id: str) -> list[CameraState]:
        """List all camera devices belonging to a user."""
        ...

    @abstractmethod
    async def update_state(
        self,
        device_id: str,
        is_recording: bool,
        stream_url: str | None,
        last_command: str | None,
    ) -> None:
        """Update the state of a camera device (from telemetry)."""
        ...

    @abstractmethod
    async def save_command_log(self, cmd: CommandLog) -> None:
        """Save a command log entry."""
        ...

    @abstractmethod
    async def record_telemetry(
        self,
        device_id: str,
        is_recording: bool,
        stream_url: str | None,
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
