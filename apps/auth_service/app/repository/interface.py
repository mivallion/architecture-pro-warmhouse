"""Repository interface for Auth Service."""

from abc import ABC, abstractmethod
from uuid import UUID

from app.models.domain import House, HouseModule, RefreshToken, User


class AuthRepository(ABC):
    """Abstract repository for auth persistence."""

    @abstractmethod
    async def get_user_by_email(self, email: str) -> User | None:
        """Find user by email address."""
        ...

    @abstractmethod
    async def get_user_by_id(self, user_id: UUID) -> User | None:
        """Find user by their UUID."""
        ...

    @abstractmethod
    async def create_user(self, user: User) -> User:
        """Persist a new user."""
        ...

    @abstractmethod
    async def get_houses_by_owner(self, owner_id: UUID) -> list[House]:
        """List houses owned by a user."""
        ...

    @abstractmethod
    async def create_house(self, house: House) -> House:
        """Persist a new house."""
        ...

    @abstractmethod
    async def save_refresh_token(self, token: RefreshToken) -> None:
        """Store a refresh token hash."""
        ...

    @abstractmethod
    async def get_refresh_token(self, hash: str) -> RefreshToken | None:
        """Look up a refresh token by its hash."""
        ...

    @abstractmethod
    async def delete_refresh_token(self, hash: str) -> None:
        """Remove a refresh token from storage."""
        ...
    @abstractmethod
    async def get_house_modules(self, house_id: UUID) -> list[HouseModule]:
        """List active modules for a house."""
        ...

    @abstractmethod
    async def activate_module(self, house_module: HouseModule) -> HouseModule:
        """Activate (or re-activate) a module for a house."""
        ...

    @abstractmethod
    async def get_house_module(
        self, house_id: UUID, module_type: str
    ) -> HouseModule | None:
        """Find a house module by house and type."""
        ...
