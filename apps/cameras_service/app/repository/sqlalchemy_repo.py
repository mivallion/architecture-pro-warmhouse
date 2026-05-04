"""SQLAlchemy async repository implementation for Cameras."""

import logging
from datetime import datetime, timezone

from sqlalchemy import delete, insert, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.db import CameraCommandLogDB, CameraDB, CameraTelemetryDB
from app.models.domain import CameraState, CommandLog
from app.repository.interface import CamerasRepository, DeviceNotFoundError

logger = logging.getLogger(__name__)


def _camera_db_to_domain(db_camera: CameraDB) -> CameraState:
    """Map ORM model to domain model."""
    return CameraState(
        device_id=db_camera.device_id,
        user_id=db_camera.user_id,
        house_id=db_camera.house_id,
        name=db_camera.name,
        is_recording=db_camera.is_recording,
        stream_url=db_camera.stream_url,
        last_command=db_camera.last_command,
        updated_at=db_camera.updated_at,
    )


def _domain_to_db(state: CameraState) -> CameraDB:
    """Map domain model to ORM model."""
    return CameraDB(
        device_id=state.device_id,
        user_id=state.user_id,
        house_id=state.house_id,
        name=state.name,
        is_recording=state.is_recording,
        stream_url=state.stream_url,
        last_command=state.last_command,
        updated_at=state.updated_at,
    )


class CamerasRepositoryImpl(CamerasRepository):
    """Async SQLAlchemy implementation of CamerasRepository."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create_device(self, device: CameraState) -> CameraState:
        db_camera = _domain_to_db(device)
        stmt = (
            insert(CameraDB)
            .values(
                device_id=db_camera.device_id,
                user_id=db_camera.user_id,
                house_id=db_camera.house_id,
                name=db_camera.name,
                is_recording=db_camera.is_recording,
                stream_url=db_camera.stream_url,
                last_command=db_camera.last_command,
                updated_at=db_camera.updated_at,
            )
            .returning(CameraDB)
        )
        result = await self._session.execute(stmt)
        row = result.scalar_one()
        return _camera_db_to_domain(row)

    async def update_device(self, device: CameraState) -> CameraState:
        stmt = (
            update(CameraDB)
            .where(CameraDB.device_id == device.device_id)
            .values(
                name=device.name,
                updated_at=device.updated_at,
            )
            .returning(CameraDB)
        )
        result = await self._session.execute(stmt)
        row = result.scalar_one_or_none()
        if row is None:
            raise DeviceNotFoundError(device.device_id)
        return _camera_db_to_domain(row)

    async def delete_device(self, user_id: str, device_id: str) -> None:
        stmt = delete(CameraDB).where(
            CameraDB.device_id == device_id, CameraDB.user_id == user_id
        )
        result = await self._session.execute(stmt)
        if result.rowcount == 0:
            raise DeviceNotFoundError(device_id)

    async def assign_to_house(
        self, user_id: str, device_id: str, house_id: str
    ) -> CameraState:
        stmt = (
            update(CameraDB)
            .where(CameraDB.device_id == device_id, CameraDB.user_id == user_id)
            .values(house_id=house_id, updated_at=datetime.now(timezone.utc))
            .returning(CameraDB)
        )
        result = await self._session.execute(stmt)
        row = result.scalar_one_or_none()
        if row is None:
            raise DeviceNotFoundError(device_id)
        return _camera_db_to_domain(row)

    async def get_state(self, device_id: str) -> CameraState | None:
        stmt = select(CameraDB).where(CameraDB.device_id == device_id)
        result = await self._session.execute(stmt)
        row = result.scalar_one_or_none()
        if row is None:
            return None
        return _camera_db_to_domain(row)

    async def list_by_house(
        self, user_id: str, house_id: str
    ) -> list[CameraState]:
        stmt = select(CameraDB).where(
            CameraDB.user_id == user_id, CameraDB.house_id == house_id
        )
        result = await self._session.execute(stmt)
        rows = result.scalars().all()
        return [_camera_db_to_domain(row) for row in rows]

    async def list_by_user(self, user_id: str) -> list[CameraState]:
        stmt = select(CameraDB).where(CameraDB.user_id == user_id)
        result = await self._session.execute(stmt)
        rows = result.scalars().all()
        return [_camera_db_to_domain(row) for row in rows]

    async def update_state(
        self,
        device_id: str,
        is_recording: bool,
        stream_url: str | None,
        last_command: str | None,
    ) -> None:
        stmt = (
            update(CameraDB)
            .where(CameraDB.device_id == device_id)
            .values(
                is_recording=is_recording,
                stream_url=stream_url,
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
        stmt = insert(CameraCommandLogDB).values(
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
        is_recording: bool,
        stream_url: str | None,
    ) -> None:
        stmt = insert(CameraTelemetryDB).values(
            device_id=device_id,
            is_recording=is_recording,
            stream_url=stream_url,
            recorded_at=datetime.now(timezone.utc),
        )
        await self._session.execute(stmt)

    async def get_telemetry_history(
        self,
        device_id: str,
        limit: int = 100,
        since: datetime | None = None,
    ) -> list[dict]:
        stmt = select(CameraTelemetryDB).where(
            CameraTelemetryDB.device_id == device_id
        )
        if since is not None:
            stmt = stmt.where(CameraTelemetryDB.recorded_at >= since)
        stmt = stmt.order_by(CameraTelemetryDB.recorded_at.desc()).limit(limit)
        result = await self._session.execute(stmt)
        rows = result.scalars().all()
        return [
            {
                "device_id": row.device_id,
                "is_recording": row.is_recording,
                "stream_url": row.stream_url,
                "recorded_at": row.recorded_at,
            }
            for row in rows
        ]
