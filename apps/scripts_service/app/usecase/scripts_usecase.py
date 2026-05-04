"""Scripts use case implementation."""

import json
import logging
import uuid as _uuid
from datetime import datetime, timezone

from app.metrics import scripts_errors_total
from app.models.domain import Script
from app.models.dto import ScriptResponse
from app.repository.interface import ScriptNotFoundError, ScriptsRepository
from app.usecase.interfaces import ScriptsManagementUsecase, ScriptsQueryUsecase

logger = logging.getLogger(__name__)


class ScriptsUsecaseImpl(ScriptsManagementUsecase, ScriptsQueryUsecase):
    """Single implementation of all scripts use cases."""

    def __init__(self, repo: ScriptsRepository) -> None:
        self._repo = repo

    def _validate_content(self, content: str) -> None:
        """Validate that content is a valid JSON with condition and action."""
        try:
            data = json.loads(content)
        except json.JSONDecodeError:
            raise ValueError("Content must be a valid JSON string")

        if "condition" not in data:
            raise ValueError("Content must contain a 'condition' field")
        if "action" not in data:
            raise ValueError("Content must contain an 'action' field")

        condition = data["condition"]
        if "device_id" not in condition:
            raise ValueError("Condition must contain a 'device_id' field")

        action = data["action"]
        if "device_id" not in action:
            raise ValueError("Action must contain a 'device_id' field")
        if "command" not in action:
            raise ValueError("Action must contain a 'command' field")

    # ── Management ──────────────────────────────────────────────────

    async def create_script(
        self,
        user_id: str,
        house_id: str,
        name: str,
        content: str,
        is_active: bool,
    ) -> ScriptResponse:
        self._validate_content(content)
        script_id = str(_uuid.uuid4())
        now = datetime.now(timezone.utc)
        script = Script(
            script_id=script_id,
            user_id=user_id,
            house_id=house_id,
            name=name,
            content=content,
            is_active=is_active,
            created_at=now,
            updated_at=now,
        )
        created = await self._repo.create(script)
        return ScriptResponse.model_validate(created)

    async def update_script(
        self,
        user_id: str,
        script_id: str,
        name: str | None,
        content: str | None,
    ) -> ScriptResponse:
        current = await self._repo.get_by_id(script_id)
        if current is None or current.user_id != user_id:
            raise ScriptNotFoundError(script_id)
        if content is not None:
            self._validate_content(content)
            current.content = content
        if name is not None:
            current.name = name
        current.updated_at = datetime.now(timezone.utc)
        updated = await self._repo.update(current)
        return ScriptResponse.model_validate(updated)

    async def delete_script(self, user_id: str, script_id: str) -> None:
        await self._repo.delete(user_id, script_id)

    async def activate_script(self, script_id: str) -> ScriptResponse:
        try:
            result = await self._repo.activate(script_id)
            return ScriptResponse.model_validate(result)
        except ScriptNotFoundError:
            raise
        except Exception as exc:
            logger.error(
                "Failed to activate script",
                extra={"script_id": script_id, "error": str(exc)},
            )
            scripts_errors_total.labels(type="repository").inc()
            raise

    async def deactivate_script(self, script_id: str) -> ScriptResponse:
        try:
            result = await self._repo.deactivate(script_id)
            return ScriptResponse.model_validate(result)
        except ScriptNotFoundError:
            raise
        except Exception as exc:
            logger.error(
                "Failed to deactivate script",
                extra={"script_id": script_id, "error": str(exc)},
            )
            scripts_errors_total.labels(type="repository").inc()
            raise

    # ── Query ───────────────────────────────────────────────────────

    async def get_by_id(self, script_id: str) -> ScriptResponse:
        script = await self._repo.get_by_id(script_id)
        if script is None:
            raise ScriptNotFoundError(script_id)
        return ScriptResponse.model_validate(script)

    async def list_by_house(
        self, user_id: str, house_id: str
    ) -> list[ScriptResponse]:
        scripts = await self._repo.list_by_house(user_id, house_id)
        return [ScriptResponse.model_validate(s) for s in scripts]
