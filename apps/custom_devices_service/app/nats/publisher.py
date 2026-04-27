"""NATS JetStream publisher for custom device commands."""

import json
import logging

import nats
from nats.aio.client import Client as NATSClient
from nats.js.client import JetStreamContext

logger = logging.getLogger(__name__)


class NATSPublisher:
    """Publishes custom device commands to NATS JetStream."""

    def __init__(self, nc_url: str, subject: str) -> None:
        self._nc_url = nc_url
        self._subject = subject
        self.nc: NATSClient | None = None
        self.js: JetStreamContext | None = None

    async def connect(self) -> None:
        """Establish connection to NATS and get JetStream context."""
        logger.info("Connecting to NATS", extra={"url": self._nc_url})
        try:
            self.nc = await nats.connect(self._nc_url)
            self.js = self.nc.jetstream()
            # Ensure stream exists for commands
            try:
                await self.js.add_stream(
                    name="commands",
                    subjects=["commands.>"],
                )
            except Exception:
                pass  # Stream may already exist
            logger.info("NATS publisher connected successfully")
        except Exception as exc:
            logger.error(
                "Failed to connect to NATS",
                extra={"url": self._nc_url, "error": str(exc)},
            )
            raise

    async def close(self) -> None:
        """Close NATS connection gracefully."""
        if self.nc is not None:
            logger.info("Closing NATS publisher connection")
            await self.nc.close()
            self.nc = None
            self.js = None

    async def publish(
        self,
        subject: str,
        payload: dict,
        dedup_key: str | None = None,
    ) -> None:
        """Publish a message to JetStream.

        Args:
            subject: NATS subject to publish to.
            payload: Dictionary payload to serialize as JSON.
            dedup_key: Optional deduplication key (Nats-Msg-Id header).
        """
        if self.js is None:
            raise RuntimeError("NATSPublisher is not connected")

        data = json.dumps(payload).encode("utf-8")

        headers: dict[str, str] = {}
        if dedup_key is not None:
            headers["Nats-Msg-Id"] = dedup_key

        await self.js.publish(
            subject=subject,
            payload=data,
            headers=headers if headers else None,
        )
        logger.debug(
            "Published message to NATS",
            extra={
                "subject": subject,
                "dedup_key": dedup_key,
            },
        )
