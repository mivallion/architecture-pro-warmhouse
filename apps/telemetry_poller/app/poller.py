"""Telemetry Poller — periodically polls Mock Device APIs and publishes to NATS."""

import asyncio
import json
import logging

import httpx
import nats
from nats.aio.client import Client as NATSClient
from nats.js.client import JetStreamContext

from app.metrics import poller_polls_total, poller_poll_errors_total

logger = logging.getLogger(__name__)


class TelemetryPoller:
    """Polls Mock Device APIs and publishes telemetry to NATS."""

    def __init__(
        self,
        nc_url: str,
        mock_api_url: str,
        poll_interval: int,
        device_ids_str: str,
    ) -> None:
        self._nc_url = nc_url
        self._mock_api_url = mock_api_url
        self._poll_interval = poll_interval
        self._devices = self._parse_device_ids(device_ids_str)
        self.nc: NATSClient | None = None
        self.js: JetStreamContext | None = None
        self._http_client: httpx.AsyncClient | None = None
        self._running = False

    def _parse_device_ids(self, device_ids_str: str) -> dict[str, list[str]]:
        """Parse comma-separated device IDs and categorize by type."""
        devices: dict[str, list[str]] = {"gates": [], "lights": [], "cameras": [], "custom-devices": []}
        for device_id in device_ids_str.split(","):
            device_id = device_id.strip()
            if device_id.startswith("gate-"):
                devices["gates"].append(device_id)
            elif device_id.startswith("light-"):
                devices["lights"].append(device_id)
            elif device_id.startswith("camera-"):
                devices["cameras"].append(device_id)
            elif device_id.startswith("custom-"):
                devices["custom-devices"].append(device_id)
        return devices

    async def start(self) -> None:
        """Connect to NATS and start the polling loop."""
        logger.info(
            "Starting Telemetry Poller",
            extra={
                "nats_url": self._nc_url,
                "mock_api_url": self._mock_api_url,
                "poll_interval": self._poll_interval,
                "devices": self._devices,
            },
        )

        self._http_client = httpx.AsyncClient(timeout=5.0)

        # Connect to NATS with limited retry (fail fast if unavailable)
        try:
            self.nc = await nats.connect(
                self._nc_url,
                max_reconnect_attempts=3,
                reconnect_time_wait=2,
            )
            self.js = self.nc.jetstream()
            # Ensure telemetry stream exists
            try:
                await self.js.add_stream(
                    name="telemetry",
                    subjects=["telemetry.>"],
                )
            except Exception:
                pass  # Stream may already exist
            logger.info("Connected to NATS successfully")
        except Exception as exc:
            logger.warning(
                "Failed to connect to NATS, polling will run without publishing",
                extra={"error": str(exc)},
            )

        self._running = True

        # Run polling loop as background task
        self._task = asyncio.create_task(self._poll_loop())

        logger.info("Telemetry Poller started successfully")

    async def stop(self) -> None:
        """Gracefully stop the polling loop and close connections."""
        logger.info("Stopping Telemetry Poller")
        self._running = False

        if hasattr(self, "_task"):
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass

        if self._http_client:
            await self._http_client.aclose()

        if self.nc:
            await self.nc.close()

        logger.info("Telemetry Poller stopped")

    async def _poll_loop(self) -> None:
        """Main polling loop."""
        while self._running:
            try:
                await self._poll_devices()
            except Exception as exc:
                logger.error(f"Poll loop error: {exc}")
            await asyncio.sleep(self._poll_interval)

    async def _poll_devices(self) -> None:
        """Poll all configured devices."""
        for device_type, device_ids in self._devices.items():
            for device_id in device_ids:
                try:
                    status = await self._fetch_status(device_type, device_id)
                    if status:
                        await self._publish_telemetry(device_type, status)
                        poller_polls_total.labels(device_type=device_type).inc()
                except Exception as exc:
                    logger.error(
                        f"Error polling {device_type}/{device_id}: {exc}"
                    )
                    poller_poll_errors_total.labels(device_type=device_type).inc()

    async def _fetch_status(
        self, device_type: str, device_id: str
    ) -> dict | None:
        """Fetch device status from Mock API."""
        url = f"{self._mock_api_url}/{device_type}/{device_id}/status"
        logger.debug(f"Fetching status from {url}")
        response = await self._http_client.get(url)
        if response.status_code == 200:
            return response.json()
        logger.warning(
            f"Non-200 response from {url}: {response.status_code}"
        )
        return None

    async def _publish_telemetry(
        self, device_type: str, status: dict
    ) -> None:
        """Publish status to NATS telemetry subject."""
        if self.js is None:
            return

        subject = f"telemetry.{device_type}"
        data = json.dumps(status).encode("utf-8")
        await self.js.publish(subject=subject, payload=data)
        logger.debug(f"Published telemetry to {subject}")
