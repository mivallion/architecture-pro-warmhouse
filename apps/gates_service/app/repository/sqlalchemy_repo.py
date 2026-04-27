"""SQLAlchemy async repository implementation for Gates."""

import logging
from datetime import datetime, timezone

from sqlalchemy import delete, insert, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.db import CommandLogDB, GateDB, GateTelemetryDB
from app.models.domain import CommandLog, GateState
from app.repository.interface import DeviceNotFoundError, GatesRepository

logger = logging.getLogger(__name__)


def _gate_db_to_domain(db_gate: GateDB) -> GateState:
    """Map ORM model to domain model."""
    return GateState(
        device_id=db_gate.device_id,
        user_id=db_gate.user_id,
        house_id=db_gate.house_id,
        name=db_gate.name,
        is_open=db_gate.is_open,
        is_locked=db_gate.is_locked,
        last_command=db_gate.last_command,
        updated_at=db_gate.updated_at,
    )


def _domain_to_db(state: GateState) -> GateDB:
    """Map domain model to ORM model."""
    return GateDB(
        device_id=state.device_id,
        user_id=state.user_id,
        house_id=state.house_id,
        name=state.name,
        is_open=state.is_open,
        is_locked=state.is_locked,
        last_command=state.last_command,
        updated_at=state.updated_at,
    )


class GatesRepositoryImpl(GatesRepository):
    """Async SQLAlchemy implementation of GatesRepository."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create_device(self, device: GateState) -> GateState:
        db_gate = _domain_to_db(device)
        stmt = (
            insert(GateDB)
            .values(
                device_id=db_gate.device_id,
                user_id=db_gate.user_id,
                house_id=db_gate.house_id,
                name=db_gate.name,
                is_open=db_gate.is_open,
                is_locked=db_gate.is_locked,
                last_command=db_gate.last_command,
                updated_at=db_gate.updated_at,
            )
            .returning(GateDB)
        )
        result = await self._session.execute(stmt)
        row = result.scalar_one()
        return _gate_db_to_domain(row)

    async def update_device(self, device: GateState) -> GateState:
        stmt = (
            update(GateDB)
            .where(GateDB.device_id == device.device_id)
            .values(
                name=device.name,
                updated_at=device.updated_at,
            )
            .returning(GateDB)
        )
        result = await self._session.execute(stmt)
        row = result.scalar_one_or_none()
        if row is None:
            raise DeviceNotFoundError(device.device_id)
        return _gate_db_to_domain(row)

    async def delete_device(self, user_id: str, device_id: str) -> None:
        stmt = delete(GateDB).where(
            GateDB.device_id == device_id, GateDB.user_id == user_id
        )
        result = await self._session.execute(stmt)
        if result.rowcount == 0:
            raise DeviceNotFoundError(device_id)

    async def assign_to_house(
        self, user_id: str, device_id: str, house_id: str
    ) -> GateState:
        stmt = (
            update(GateDB)
            .where(GateDB.device_id == device_id, GateDB.user_id == user_id)
            .values(house_id=house_id, updated_at=datetime.now(timezone.utc))
            .returning(GateDB)
        )
        result = await self._session.execute(stmt)
        row = result.scalar_one_or_none()
        if row is None:
            raise DeviceNotFoundError(device_id)
        return _gate_db_to_domain(row)

    async def get_state(self, device_id: str) -> GateState | None:
        stmt = select(GateDB).where(GateDB.device_id == device_id)
        result = await self._session.execute(stmt)
        row = result.scalar_one_or_none()
        if row is None:
            return None
        return _gate_db_to_domain(row)

    async def list_by_house(
        self, user_id: str, house_id: str
    ) -> list[GateState]:
        stmt = select(GateDB).where(
            GateDB.user_id == user_id, GateDB.house_id == house_id
        )
        result = await self._session.execute(stmt)
        rows = result.scalars().all()
        return [_gate_db_to_domain(row) for row in rows]

    async def list_by_user(self, user_id: str) -> list[GateState]:
        stmt = select(GateDB).where(GateDB.user_id == user_id)
        result = await self._session.execute(stmt)
        rows = result.scalars().all()
        return [_gate_db_to_domain(row) for row in rows]

    async def update_state(
        self,
        device_id: str,
        is_open: bool,
        is_locked: bool,
        last_command: str | None,
    ) -> None:
        stmt = (
            update(GateDB)
            .where(GateDB.device_id == device_id)
            .values(
                is_open=is_open,
                is_locked=is_locked,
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
        is_open: bool,
        is_locked: bool,
    ) -> None:
        stmt = insert(GateTelemetryDB).values(
            device_id=device_id,
            is_open=is_open,
            is_locked=is_locked,
            recorded_at=datetime.now(timezone.utc),
        )
        await self._session.execute(stmt)

    async def get_telemetry_history(
        self,
        device_id: str,
        limit: int = 100,
        since: datetime | None = None,
    ) -> list[dict]:
        stmt = select(GateTelemetryDB).where(
            GateTelemetryDB.device_id == device_id
        )
        if since is not None:
            stmt = stmt.where(GateTelemetryDB.recorded_at >= since)
        stmt = stmt.order_by(GateTelemetryDB.recorded_at.desc()).limit(limit)
        result = await self._session.execute(stmt)
        rows = result.scalars().all()
        return [
            {
                "device_id": row.device_id,
                "is_open": row.is_open,
                "is_locked": row.is_locked,
                "recorded_at": row.recorded_at,
            }
            for row in rows
        ]
