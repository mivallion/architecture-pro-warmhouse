"""Repository interface for Scripts Service."""

from abc import ABC, abstractmethod

from app.models.domain import Script, ScriptExecutionLog


class ScriptNotFoundError(Exception):
    """Raised when a script is not found."""

    def __init__(self, script_id: str) -> None:
        super().__init__(f"Script with id '{script_id}' not found")
        self.script_id = script_id


class ScriptsRepository(ABC):
    """Abstract repository for script persistence."""

    @abstractmethod
    async def create(self, script: Script) -> Script:
        """Create a new script."""
        ...

    @abstractmethod
    async def update(self, script: Script) -> Script:
        """Update an existing script."""
        ...

    @abstractmethod
    async def delete(self, user_id: str, script_id: str) -> None:
        """Delete a script by user and script ID."""
        ...

    @abstractmethod
    async def activate(self, script_id: str) -> Script:
        """Activate a script."""
        ...

    @abstractmethod
    async def deactivate(self, script_id: str) -> Script:
        """Deactivate a script."""
        ...

    @abstractmethod
    async def get_by_id(self, script_id: str) -> Script | None:
        """Get a script by ID."""
        ...

    @abstractmethod
    async def list_by_house(
        self, user_id: str, house_id: str
    ) -> list[Script]:
        """List all scripts belonging to a house."""
        ...

    @abstractmethod
    async def list_active_by_device(
        self, house_id: str, device_id: str
    ) -> list[Script]:
        """List all active scripts that have a condition matching the device."""
        ...

    @abstractmethod
    async def save_execution_log(self, log: ScriptExecutionLog) -> None:
        """Save a script execution log entry."""
        ...
