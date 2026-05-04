"""Usecase interfaces for Scripts Service."""

from abc import ABC, abstractmethod

from app.models.dto import ScriptResponse


class ScriptsManagementUsecase(ABC):
    """Use case for managing scripts (CRUD and activate/deactivate)."""

    @abstractmethod
    async def create_script(
        self,
        user_id: str,
        house_id: str,
        name: str,
        content: str,
        is_active: bool,
    ) -> ScriptResponse: ...

    @abstractmethod
    async def update_script(
        self,
        user_id: str,
        script_id: str,
        name: str | None,
        content: str | None,
    ) -> ScriptResponse: ...

    @abstractmethod
    async def delete_script(
        self, user_id: str, script_id: str
    ) -> None: ...

    @abstractmethod
    async def activate_script(
        self, script_id: str
    ) -> ScriptResponse: ...

    @abstractmethod
    async def deactivate_script(
        self, script_id: str
    ) -> ScriptResponse: ...


class ScriptsQueryUsecase(ABC):
    """Use case for querying scripts."""

    @abstractmethod
    async def get_by_id(
        self, script_id: str
    ) -> ScriptResponse: ...

    @abstractmethod
    async def list_by_house(
        self, user_id: str, house_id: str
    ) -> list[ScriptResponse]: ...
