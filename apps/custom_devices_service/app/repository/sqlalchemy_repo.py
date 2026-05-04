"""SQLAlchemy async repository implementation for Custom Devices."""

import logging
from datetime import datetime, timezone

from sqlalchemy import delete, insert, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.db import CommandLogDB, CustomDeviceDB, CustomDeviceTelemetryDB
from app.models.domain import CommandLog, CustomDeviceState
from app.repository.interface import CustomDevicesRepository, DeviceNotFoundError

logger = logging.getLogger(__name__)


def _device_db_to_domain(db_device: CustomDeviceDB) -> CustomDeviceState:
    """Map ORM model to domain model."""
    return CustomDeviceState(
        device_id=db_device.device_id,
        user_id=db_device.user_id,
        house_id=db_device.house_id,
        name=db_device.name,
        protocol=db_device.protocol,
        state=db_device.state,
        last_command=db_device.last_command,
        updated_at=db_device.updated_at,
    )


def _domain_to_db(state: CustomDeviceState) -> CustomDeviceDB:
    """Map domain model to ORM model."""
    return CustomDeviceDB(
        device_id=state.device_id,
        user_id=state.user_id,
        house_id=state.house_id,
        name=state.name,
        protocol=state.protocol,
        state=state.state,
        last_command=state.last_command,
        updated_at=state.updated_at,
    )


class CustomDevicesRepositoryImpl(CustomDevicesRepository):
    """Async SQLAlchemy implementation of CustomDevicesRepository."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create_device(self, device: CustomDeviceState) -> CustomDeviceState:
        db_device = _domain_to_db(device)
        stmt = (
            insert(CustomDeviceDB)
            .values(
                device_id=db_device.device_id,
                user_id=db_device.user_id,
                house_id=db_device.house_id,
                name=db_device.name,
                protocol=db_device.protocol,
                state=db_device.state,
                last_command=db_device.last_command,
                updated_at=db_device.updated_at,
            )
            .returning(CustomDeviceDB)
        )
        result = await self._session.execute(stmt)
        row = result.scalar_one()
        return _device_db_to_domain(row)

    async def update_device(self, device: CustomDeviceState) -> CustomDeviceState:
        stmt = (
            update(CustomDeviceDB)
            .where(CustomDeviceDB.device_id == device.device_id)
            .values(
                name=device.name,
                updated_at=device.updated_at,
            )
            .returning(CustomDeviceDB)
        )
        result = await self._session.execute(stmt)
        row = result.scalar_one_or_none()
        if row is None:
            raise DeviceNotFoundError(device.device_id)
        return _device_db_to_domain(row)

    async def delete_device(self, user_id: str, device_id: str) -> None:
        stmt = delete(CustomDeviceDB).where(
            CustomDeviceDB.device_id == device_id, CustomDeviceDB.user_id == user_id
        )
        result = await self._session.execute(stmt)
        if result.rowcount == 0:
            raise DeviceNotFoundError(device_id)

    async def assign_to_house(
        self, user_id: str, device_id: str, house_id: str
    ) -> CustomDeviceState:
        stmt = (
            update(CustomDeviceDB)
            .where(CustomDeviceDB.device_id == device_id, CustomDeviceDB.user_id == user_id)
            .values(house_id=house_id, updated_at=datetime.now(timezone.utc))
            .returning(CustomDeviceDB)
        )
        result = await self._session.execute(stmt)
        row = result.scalar_one_or_none()
        if row is None:
            raise DeviceNotFoundError(device_id)
        return _device_db_to_domain(row)

    async def get_state(self, device_id: str) -> CustomDeviceState | None:
        stmt = select(CustomDeviceDB).where(CustomDeviceDB.device_id == device_id)
        result = await self._session.execute(stmt)
        row = result.scalar_one_or_none()
        if row is None:
            return None
        return _device_db_to_domain(row)

    async def list_by_house(
        self, user_id: str, house_id: str
    ) -> list[CustomDeviceState]:
        stmt = select(CustomDeviceDB).where(
            CustomDeviceDB.user_id == user_id, CustomDeviceDB.house_id == house_id
        )
        result = await self._session.execute(stmt)
        rows = result.scalars().all()
        return [_device_db_to_domain(row) for row in rows]

    async def list_by_user(self, user_id: str) -> list[CustomDeviceState]:
        stmt = select(CustomDeviceDB).where(CustomDeviceDB.user_id == user_id)
        result = await self._session.execute(stmt)
        rows = result.scalars().all()
        return [_device_db_to_domain(row) for row in rows]

    async def update_state(
        self,
        device_id: str,
        state: str,
        last_command: str | None,
    ) -> None:
        stmt = (
            update(CustomDeviceDB)
            .where(CustomDeviceDB.device_id == device_id)
            .values(
                state=state,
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
        state: str,
    ) -> None:
        stmt = insert(CustomDeviceTelemetryDB).values(
            device_id=device_id,
            state=state,
            recorded_at=datetime.now(timezone.utc),
        )
        await self._session.execute(stmt)

    async def get_telemetry_history(
        self,
        device_id: str,
        limit: int = 100,
        since: datetime | None = None,
    ) -> list[dict]:
        stmt = select(CustomDeviceTelemetryDB).where(
            CustomDeviceTelemetryDB.device_id == device_id
        )
        if since is not None:
            stmt = stmt.where(CustomDeviceTelemetryDB.recorded_at >= since)
        stmt = stmt.order_by(CustomDeviceTelemetryDB.recorded_at.desc()).limit(limit)
        result = await self._session.execute(stmt)
        rows = result.scalars().all()
        return [
            {
                "device_id": row.device_id,
                "state": row.state,
                "recorded_at": row.recorded_at,
            }
            for row in rows
        ]
