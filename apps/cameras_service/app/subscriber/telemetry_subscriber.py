"""NATS telemetry subscriber for camera state updates."""

import json
import logging

import nats
from nats.aio.client import Client as NATSClient
from nats.aio.msg import Msg
from nats.js.client import JetStreamContext
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.metrics import cameras_errors_total, cameras_telemetry_received_total
from app.repository.sqlalchemy_repo import CamerasRepositoryImpl

logger = logging.getLogger(__name__)


class CamerasTelemetrySubscriber:
    """Subscribes to camera telemetry updates via NATS JetStream."""

    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession],
        nc_url: str,
        subject: str,
        queue_group: str,
    ) -> None:
        self._session_factory = session_factory
        self._nc_url = nc_url
        self._subject = subject
        self._queue_group = queue_group
        self.nc: NATSClient | None = None
        self.js: JetStreamContext | None = None
        self._subscription = None

    async def start(self) -> None:
        """Connect to NATS and start subscribing to telemetry."""
        logger.info(
            "Starting telemetry subscriber",
            extra={
                "url": self._nc_url,
                "subject": self._subject,
                "queue_group": self._queue_group,
            },
        )
        try:
            self.nc = await nats.connect(self._nc_url)
            self.js = self.nc.jetstream()
        except Exception as exc:
            logger.error(
                "Failed to connect to NATS for telemetry",
                extra={"error": str(exc)},
            )
            cameras_errors_total.labels(type="nats").inc()
            raise

        try:
            # Ensure stream exists before subscribing
            try:
                await self.js.add_stream(
                    name="telemetry-cameras",
                    subjects=[self._subject],
                )
            except Exception:
                pass  # Stream may already exist

            self._subscription = await self.js.subscribe(
                subject=self._subject,
                queue=self._queue_group,
                cb=self._on_telemetry,
            )
            logger.info("Telemetry subscriber started successfully")
        except Exception as exc:
            logger.error(
                "Failed to subscribe to telemetry subject",
                extra={"error": str(exc)},
            )
            cameras_errors_total.labels(type="nats").inc()
            raise

    async def stop(self) -> None:
        """Drain subscription and close NATS connection."""
        logger.info("Stopping telemetry subscriber")
        if self._subscription is not None:
            await self._subscription.unsubscribe()
            self._subscription = None
        if self.nc is not None:
            await self.nc.close()
            self.nc = None
            self.js = None

    async def _on_telemetry(self, msg: Msg) -> None:
        """Handle incoming telemetry message.

        Creates a fresh DB session per message to avoid stale sessions.
        """
        try:
            data = json.loads(msg.data.decode("utf-8"))
            device_id = data["device_id"]
            is_recording = data["is_recording"]
            stream_url = data.get("stream_url")
            last_command = data.get("last_command")
        except (json.JSONDecodeError, KeyError) as exc:
            logger.error(
                "Failed to parse telemetry message",
                extra={"error": str(exc)},
            )
            cameras_errors_total.labels(type="validation").inc()
            await msg.nak()
            return

        try:
            async with self._session_factory() as session:
                repo = CamerasRepositoryImpl(session)
                await repo.update_state(
                    device_id=device_id,
                    is_recording=is_recording,
                    stream_url=stream_url,
                    last_command=last_command,
                )
                await repo.record_telemetry(
                    device_id=device_id,
                    is_recording=is_recording,
                    stream_url=stream_url,
                )
                await session.commit()
            cameras_telemetry_received_total.inc()
            await msg.ack()
        except Exception as exc:
            logger.error(
                "Failed to process telemetry update",
                extra={"device_id": device_id, "error": str(exc)},
            )
            cameras_errors_total.labels(type="repository").inc()
            await msg.nak()
