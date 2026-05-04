"""Cameras use case implementation."""

import logging
import uuid as _uuid
from datetime import datetime, timezone

from app.metrics import cameras_commands_total, cameras_errors_total
from app.models.domain import CameraState, CommandLog
from app.models.dto import CameraResponse, CameraStatusResponse, CommandResponse
from app.nats.publisher import NATSPublisher
from app.repository.interface import CamerasRepository, DeviceNotFoundError
from app.usecase.interfaces import (
    CameraControlUsecase,
    CameraManagementUsecase,
    CameraQueryUsecase,
)

logger = logging.getLogger(__name__)


class CamerasUsecaseImpl(
    CameraManagementUsecase, CameraControlUsecase, CameraQueryUsecase
):
    """Single implementation of all camera use cases."""

    def __init__(self, repo: CamerasRepository, nats_publisher: NATSPublisher) -> None:
        self._repo = repo
        self._nats = nats_publisher

    # ── Management ──────────────────────────────────────────────────

    async def create_device(
        self, user_id: str, house_id: str, name: str
    ) -> CameraResponse:
        device_id = str(_uuid.uuid4())
        now = datetime.now(timezone.utc)
        state = CameraState(
            device_id=device_id,
            user_id=user_id,
            house_id=house_id,
            name=name,
            is_recording=False,
            stream_url=None,
            last_command=None,
            updated_at=now,
        )
        created = await self._repo.create_device(state)
        return CameraResponse.model_validate(created)

    async def update_device(
        self, user_id: str, device_id: str, name: str | None
    ) -> CameraResponse:
        current = await self._repo.get_state(device_id)
        if current is None or current.user_id != user_id:
            raise DeviceNotFoundError(device_id)
        if name is not None:
            current.name = name
        current.updated_at = datetime.now(timezone.utc)
        updated = await self._repo.update_device(current)
        return CameraResponse.model_validate(updated)

    async def delete_device(self, user_id: str, device_id: str) -> None:
        await self._repo.delete_device(user_id, device_id)

    async def assign_to_house(
        self, user_id: str, device_id: str, house_id: str
    ) -> CameraResponse:
        result = await self._repo.assign_to_house(user_id, device_id, house_id)
        return CameraResponse.model_validate(result)

    # ── Control ─────────────────────────────────────────────────────

    async def start_recording(
        self, user_id: str, device_id: str
    ) -> CommandResponse:
        return await self._publish_command(
            device_id=device_id,
            user_id=user_id,
            command="start-recording",
            status="pending",
        )

    async def stop_recording(
        self, user_id: str, device_id: str
    ) -> CommandResponse:
        return await self._publish_command(
            device_id=device_id,
            user_id=user_id,
            command="stop-recording",
            status="pending",
        )

    async def get_status(
        self, user_id: str, device_id: str
    ) -> CameraStatusResponse:
        state = await self._repo.get_state(device_id)
        if state is None:
            raise DeviceNotFoundError(device_id)
        return CameraStatusResponse.model_validate(state)

    # ── Query ───────────────────────────────────────────────────────

    async def list_by_house(
        self, user_id: str, house_id: str
    ) -> list[CameraResponse]:
        states = await self._repo.list_by_house(user_id, house_id)
        return [CameraResponse.model_validate(s) for s in states]

    async def get_telemetry(
        self,
        device_id: str,
        limit: int = 100,
        since: datetime | None = None,
    ) -> list[dict]:
        return await self._repo.get_telemetry_history(
            device_id=device_id,
            limit=limit,
            since=since,
        )
    # ── Private helpers ─────────────────────────────────────────────

    async def _publish_command(
        self,
        device_id: str,
        user_id: str,
        command: str,
        status: str,
    ) -> CommandResponse:
        # Validate device exists
        state = await self._repo.get_state(device_id)
        if state is None:
            raise DeviceNotFoundError(device_id)

        command_id = str(_uuid.uuid4())
        now = datetime.now(timezone.utc)
        payload = {
            "device_id": device_id,
            "command": command,
            "params": {},
        }

        try:
            await self._nats.publish(
                subject="commands.cameras",
                payload=payload,
                dedup_key=command_id,
            )
        except Exception as exc:
            logger.error(
                "Failed to publish command to NATS",
                extra={
                    "device_id": device_id,
                    "command": command,
                    "error": str(exc),
                },
            )
            cameras_errors_total.labels(type="nats").inc()
            raise

        # Log the command
        cmd_log = CommandLog(
            id=_uuid.UUID(command_id),
            device_id=device_id,
            user_id=user_id,
            house_id=state.house_id,
            command=command,
            status=status,
            created_at=now,
        )
        try:
            await self._repo.save_command_log(cmd_log)
        except Exception as exc:
            logger.error(
                "Failed to save command log",
                extra={"error": str(exc)},
            )
            cameras_errors_total.labels(type="repository").inc()

        # Increment metrics
        cameras_commands_total.labels(command=command).inc()

        return CommandResponse(
            device_id=device_id,
            command=command,
            status=status,
            timestamp=now,
        )
