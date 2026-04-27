"""SQLAlchemy async repository implementation for Lights."""

import logging
from datetime import datetime, timezone

from sqlalchemy import delete, insert, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.db import CommandLogDB, LightDB, LightTelemetryDB
from app.models.domain import CommandLog, LightState
from app.repository.interface import DeviceNotFoundError, LightRepository

logger = logging.getLogger(__name__)


def _light_db_to_domain(db_light: LightDB) -> LightState:
    """Map ORM model to domain model."""
    return LightState(
        device_id=db_light.device_id,
        user_id=db_light.user_id,
        house_id=db_light.house_id,
        name=db_light.name,
        is_on=db_light.is_on,
        brightness=db_light.brightness,
        last_command=db_light.last_command,
        updated_at=db_light.updated_at,
    )


def _domain_to_db(state: LightState) -> LightDB:
    """Map domain model to ORM model."""
    return LightDB(
        device_id=state.device_id,
        user_id=state.user_id,
        house_id=state.house_id,
        name=state.name,
        is_on=state.is_on,
        brightness=state.brightness,
        last_command=state.last_command,
        updated_at=state.updated_at,
    )


class LightRepositoryImpl(LightRepository):
    """Async SQLAlchemy implementation of LightRepository."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create_device(self, device: LightState) -> LightState:
        db_light = _domain_to_db(device)
        stmt = (
            insert(LightDB)
            .values(
                device_id=db_light.device_id,
                user_id=db_light.user_id,
                house_id=db_light.house_id,
                name=db_light.name,
                is_on=db_light.is_on,
                brightness=db_light.brightness,
                last_command=db_light.last_command,
                updated_at=db_light.updated_at,
            )
            .returning(LightDB)
        )
        result = await self._session.execute(stmt)
        row = result.scalar_one()
        return _light_db_to_domain(row)

    async def update_device(self, device: LightState) -> LightState:
        stmt = (
            update(LightDB)
            .where(LightDB.device_id == device.device_id)
            .values(
                name=device.name,
                updated_at=device.updated_at,
            )
            .returning(LightDB)
        )
        result = await self._session.execute(stmt)
        row = result.scalar_one_or_none()
        if row is None:
            raise DeviceNotFoundError(device.device_id)
        return _light_db_to_domain(row)

    async def delete_device(self, user_id: str, device_id: str) -> None:
        stmt = delete(LightDB).where(
            LightDB.device_id == device_id, LightDB.user_id == user_id
        )
        result = await self._session.execute(stmt)
        if result.rowcount == 0:
            raise DeviceNotFoundError(device_id)

    async def assign_to_house(
        self, user_id: str, device_id: str, house_id: str
    ) -> LightState:
        stmt = (
            update(LightDB)
            .where(LightDB.device_id == device_id, LightDB.user_id == user_id)
            .values(house_id=house_id, updated_at=datetime.now(timezone.utc))
            .returning(LightDB)
        )
        result = await self._session.execute(stmt)
        row = result.scalar_one_or_none()
        if row is None:
            raise DeviceNotFoundError(device_id)
        return _light_db_to_domain(row)

    async def get_state(self, device_id: str) -> LightState | None:
        stmt = select(LightDB).where(LightDB.device_id == device_id)
        result = await self._session.execute(stmt)
        row = result.scalar_one_or_none()
        if row is None:
            return None
        return _light_db_to_domain(row)

    async def list_by_house(
        self, user_id: str, house_id: str
    ) -> list[LightState]:
        stmt = select(LightDB).where(
            LightDB.user_id == user_id, LightDB.house_id == house_id
        )
        result = await self._session.execute(stmt)
        rows = result.scalars().all()
        return [_light_db_to_domain(row) for row in rows]

    async def list_by_user(self, user_id: str) -> list[LightState]:
        stmt = select(LightDB).where(LightDB.user_id == user_id)
        result = await self._session.execute(stmt)
        rows = result.scalars().all()
        return [_light_db_to_domain(row) for row in rows]

    async def update_state(
        self,
        device_id: str,
        is_on: bool,
        brightness: int,
        last_command: str | None,
    ) -> None:
        stmt = (
            update(LightDB)
            .where(LightDB.device_id == device_id)
            .values(
                is_on=is_on,
                brightness=brightness,
                last_command=last_command,
                updated_at=datetime.now(timezone.utc),
            )
        )
        result = await self._session.execute(stmt)
        if result.rowcount == 0:
            logger.warning(
                "update_state: device not found",
                extra={"device_id": device_id},
            )

    async def save_command_log(self, cmd: CommandLog) -> None:
        stmt = insert(CommandLogDB).values(
            id=cmd.id,
            device_id=cmd.device_id,
            user_id=cmd.user_id,
            house_id=cmd.house_id,
            command=cmd.command,
            status=cmd.status,
            created_at=cmd.created_at,
        )
        await self._session.execute(stmt)

    async def record_telemetry(
        self,
        device_id: str,
        is_on: bool,
        brightness: int,
    ) -> None:
        stmt = insert(LightTelemetryDB).values(
            device_id=device_id,
            is_on=is_on,
            brightness=brightness,
            recorded_at=datetime.now(timezone.utc),
        )
        await self._session.execute(stmt)

    async def get_telemetry_history(
        self,
        device_id: str,
        limit: int = 100,
        since: datetime | None = None,
    ) -> list[dict]:
        stmt = select(LightTelemetryDB).where(
            LightTelemetryDB.device_id == device_id
        )
        if since is not None:
            stmt = stmt.where(LightTelemetryDB.recorded_at >= since)
        stmt = stmt.order_by(LightTelemetryDB.recorded_at.desc()).limit(limit)
        result = await self._session.execute(stmt)
        rows = result.scalars().all()
        return [
            {
                "device_id": row.device_id,
                "is_on": row.is_on,
                "brightness": row.brightness,
                "recorded_at": row.recorded_at,
            }
            for row in rows
        ]
