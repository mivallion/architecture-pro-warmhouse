"""Usecase interfaces for Auth Service."""

from abc import ABC, abstractmethod
from uuid import UUID

from app.models.dto import (
    ActivateModuleRequest,
    House,
    HouseModule,
    IntrospectResponse,
    ModuleCatalogResponse,
    TokenResponse,
    UserProfile,
)


class AuthUsecase(ABC):
    """Use case for authentication and authorization."""

    @abstractmethod
    async def login(self, email: str, password: str) -> TokenResponse: ...

    @abstractmethod
    async def refresh_token(self, refresh_token_str: str) -> TokenResponse: ...

    @abstractmethod
    async def logout(self, user_id: UUID, refresh_token_str: str) -> None: ...

    @abstractmethod
    async def introspect(self, token_str: str) -> IntrospectResponse: ...

    @abstractmethod
    async def get_profile(self, user_id: UUID) -> UserProfile: ...

    @abstractmethod
    async def get_houses(self, user_id: UUID) -> list[House]: ...

    @abstractmethod
    async def create_house(
        self, user_id: UUID, name: str, address: str | None
    ) -> House: ...
    @abstractmethod
    async def register(self, email: str, password: str, name: str) -> TokenResponse: ...

    @abstractmethod
    async def get_module_catalog(self) -> ModuleCatalogResponse: ...

    @abstractmethod
    async def get_house_modules(self, house_id: UUID) -> list[HouseModule]: ...

    @abstractmethod
    async def activate_house_module(
        self, house_id: UUID, module_type: str
    ) -> HouseModule: ...
