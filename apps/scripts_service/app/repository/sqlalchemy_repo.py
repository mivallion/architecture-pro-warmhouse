"""SQLAlchemy async repository implementation for Scripts."""

import json
import logging

from sqlalchemy import and_, delete, insert, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.db import ScriptDB, ScriptExecutionLogDB
from app.models.domain import Script, ScriptExecutionLog
from app.repository.interface import ScriptNotFoundError, ScriptsRepository

logger = logging.getLogger(__name__)


def _script_db_to_domain(db_script: ScriptDB) -> Script:
    """Map ORM model to domain model."""
    return Script(
        script_id=db_script.script_id,
        user_id=db_script.user_id,
        house_id=db_script.house_id,
        name=db_script.name,
        content=db_script.content,
        is_active=db_script.is_active,
        created_at=db_script.created_at,
        updated_at=db_script.updated_at,
    )


def _domain_to_db(script: Script) -> ScriptDB:
    """Map domain model to ORM model."""
    return ScriptDB(
        script_id=script.script_id,
        user_id=script.user_id,
        house_id=script.house_id,
        name=script.name,
        content=script.content,
        is_active=script.is_active,
        created_at=script.created_at,
        updated_at=script.updated_at,
    )


class ScriptsRepositoryImpl(ScriptsRepository):
    """Async SQLAlchemy implementation of ScriptsRepository."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, script: Script) -> Script:
        db_script = _domain_to_db(script)
        stmt = (
            insert(ScriptDB)
            .values(
                script_id=db_script.script_id,
                user_id=db_script.user_id,
                house_id=db_script.house_id,
                name=db_script.name,
                content=db_script.content,
                is_active=db_script.is_active,
                created_at=db_script.created_at,
                updated_at=db_script.updated_at,
            )
            .returning(ScriptDB)
        )
        result = await self._session.execute(stmt)
        row = result.scalar_one()
        return _script_db_to_domain(row)

    async def update(self, script: Script) -> Script:
        stmt = (
            update(ScriptDB)
            .where(ScriptDB.script_id == script.script_id)
            .values(
                name=script.name,
                content=script.content,
                updated_at=script.updated_at,
            )
            .returning(ScriptDB)
        )
        result = await self._session.execute(stmt)
        row = result.scalar_one_or_none()
        if row is None:
            raise ScriptNotFoundError(script.script_id)
        return _script_db_to_domain(row)

    async def delete(self, user_id: str, script_id: str) -> None:
        stmt = delete(ScriptDB).where(
            ScriptDB.script_id == script_id,
            ScriptDB.user_id == user_id,
        )
        result = await self._session.execute(stmt)
        if result.rowcount == 0:
            raise ScriptNotFoundError(script_id)

    async def activate(self, script_id: str) -> Script:
        stmt = (
            update(ScriptDB)
            .where(ScriptDB.script_id == script_id)
            .values(is_active=True)
            .returning(ScriptDB)
        )
        result = await self._session.execute(stmt)
        row = result.scalar_one_or_none()
        if row is None:
            raise ScriptNotFoundError(script_id)
        return _script_db_to_domain(row)

    async def deactivate(self, script_id: str) -> Script:
        stmt = (
            update(ScriptDB)
            .where(ScriptDB.script_id == script_id)
            .values(is_active=False)
            .returning(ScriptDB)
        )
        result = await self._session.execute(stmt)
        row = result.scalar_one_or_none()
        if row is None:
            raise ScriptNotFoundError(script_id)
        return _script_db_to_domain(row)

    async def get_by_id(self, script_id: str) -> Script | None:
        stmt = select(ScriptDB).where(ScriptDB.script_id == script_id)
        result = await self._session.execute(stmt)
        row = result.scalar_one_or_none()
        if row is None:
            return None
        return _script_db_to_domain(row)

    async def list_by_house(
        self, user_id: str, house_id: str
    ) -> list[Script]:
        stmt = select(ScriptDB).where(
            ScriptDB.user_id == user_id,
            ScriptDB.house_id == house_id,
        )
        result = await self._session.execute(stmt)
        rows = result.scalars().all()
        return [_script_db_to_domain(row) for row in rows]

    async def list_active_by_device(
        self, house_id: str, device_id: str
    ) -> list[Script]:
        """Find active scripts where the condition references the given device_id.

        Since content is a JSON string, we filter at the Python level after
        loading all active scripts for the house.
        """
        stmt = select(ScriptDB).where(
            ScriptDB.house_id == house_id,
            ScriptDB.is_active == True,
        )
        result = await self._session.execute(stmt)
        rows = result.scalars().all()

        matching = []
        for row in rows:
            try:
                content = json.loads(row.content)
            except (json.JSONDecodeError, TypeError):
                continue
            condition = content.get("condition", {})
            if condition.get("device_id") == device_id:
                matching.append(_script_db_to_domain(row))
        return matching

    async def save_execution_log(self, log: ScriptExecutionLog) -> None:
        stmt = insert(ScriptExecutionLogDB).values(
            id=log.id,
            script_id=log.script_id,
            user_id=log.user_id,
            house_id=log.house_id,
            device_id=log.device_id,
            action=log.action,
            status=log.status,
            executed_at=log.executed_at,
        )
        await self._session.execute(stmt)
