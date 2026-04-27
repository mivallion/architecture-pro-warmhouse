"""NATS commands subscriber — forwards commands to Mock Device APIs via HTTP."""

import json
import logging

import httpx
import nats
from nats.aio.client import Client as NATSClient
from nats.aio.msg import Msg
from nats.js.client import JetStreamContext

from app.metrics import gateway_commands_forwarded_total, gateway_forward_errors_total

logger = logging.getLogger(__name__)


class CommandsSubscriber:
    """Subscribes to commands.> and forwards to Mock Device APIs via HTTP."""

    def __init__(self, nc_url: str, subject: str, queue_group: str, mock_api_url: str):
        self._nc_url = nc_url
        self._subject = subject
        self._queue_group = queue_group
        self._mock_api_url = mock_api_url
        self.nc: NATSClient | None = None
        self.js: JetStreamContext | None = None
        self._subscription = None
        self._http_client: httpx.AsyncClient | None = None

    async def start(self):
        """Connect to NATS, init HTTP client, and start subscribing."""
        logger.info(
            "Starting commands subscriber",
            extra={
                "url": self._nc_url,
                "subject": self._subject,
                "queue_group": self._queue_group,
                "mock_api_url": self._mock_api_url,
            },
        )

        # Connect NATS
        self.nc = await nats.connect(self._nc_url)
        self.js = self.nc.jetstream()

        # Init httpx client
        self._http_client = httpx.AsyncClient(timeout=5.0)

        # Ensure stream exists before subscribing
        try:
            await self.js.add_stream(
                name="commands",
                subjects=["commands.>"],
            )
        except Exception:
            pass  # Stream may already exist

        # Subscribe to JetStream with wildcard subject
        self._subscription = await self.js.subscribe(
            subject=self._subject,
            queue=self._queue_group,
            cb=self._on_command,
        )

        logger.info("Commands subscriber started successfully")

    async def stop(self):
        """Drain subscription and close connections."""
        logger.info("Stopping commands subscriber")
        if self._subscription is not None:
            await self._subscription.unsubscribe()
            self._subscription = None
        if self._http_client is not None:
            await self._http_client.aclose()
            self._http_client = None
        if self.nc is not None:
            await self.nc.close()
            self.nc = None
            self.js = None

    async def _on_command(self, msg: Msg):
        """Handle incoming command message."""
        try:
            data = json.loads(msg.data.decode("utf-8"))
            device_id = data["device_id"]
            command = data["command"]
            params = data.get("params", {})
        except (json.JSONDecodeError, KeyError) as exc:
            logger.error(
                "Failed to parse command message",
                extra={"error": str(exc)},
            )
            await msg.nak()
            return

        # Determine device type from NATS subject
        # Subject format: commands.gates or commands.lights
        subject = msg.subject
        device_type = subject.split(".")[-1] if "." in subject else "unknown"

        # Build URL and payload
        url = f"{self._mock_api_url}/{device_type}/{device_id}/command"
        payload = {"command": command, **params}

        try:
            response = await self._http_client.post(url, json=payload)
            if 200 <= response.status_code < 300:
                logger.info(
                    "Command forwarded",
                    extra={
                        "command": command,
                        "device_type": device_type,
                        "device_id": device_id,
                    },
                )
                gateway_commands_forwarded_total.labels(device_type=device_type).inc()
                await msg.ack()
            else:
                logger.error(
                    "Mock API returned non-2xx status",
                    extra={
                        "status_code": response.status_code,
                        "device_type": device_type,
                        "device_id": device_id,
                    },
                )
                gateway_forward_errors_total.labels(device_type=device_type).inc()
                await msg.nak()
        except httpx.HTTPError as exc:
            logger.error(
                "HTTP error forwarding command",
                extra={
                    "error": str(exc),
                    "device_type": device_type,
                    "device_id": device_id,
                },
            )
            gateway_forward_errors_total.labels(device_type=device_type).inc()
            await msg.nak()
