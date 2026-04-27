"""HTTP client for calling device services from Scripts Worker."""

import json
import logging

import httpx

from app.config import Settings
from app.metrics import scripts_errors_total

logger = logging.getLogger(__name__)


class DeviceHTTPClient:
    """Synchronous HTTP client for calling device service APIs.

    Maps device_type to the appropriate service URL and command endpoint.
    """

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client: httpx.AsyncClient | None = None

    async def start(self) -> None:
        """Initialize the httpx client."""
        self._client = httpx.AsyncClient()

    async def stop(self) -> None:
        """Close the httpx client."""
        if self._client:
            await self._client.aclose()

    async def execute_action(
        self,
        device_type: str,
        device_id: str,
        command: str,
        params: dict | None,
        user_id: str,
    ) -> bool:
        """Execute a device action via HTTP call.

        Returns True on success (2xx), False otherwise.
        """
        if self._client is None:
            logger.error("HTTP client not initialized")
            return False

        url = self._build_url(device_type, device_id, command)
        headers = {"X-User-Id": user_id, "Content-Type": "application/json"}

        try:
            if params:
                response = await self._client.post(
                    url, headers=headers, json=params
                )
            else:
                response = await self._client.post(
                    url, headers=headers, json={}
                )
            success = 200 <= response.status_code < 300
            if not success:
                logger.warning(
                    "Device action failed",
                    extra={
                        "device_type": device_type,
                        "device_id": device_id,
                        "command": command,
                        "status_code": response.status_code,
                        "response": response.text[:200],
                    },
                )
                scripts_errors_total.labels(type="device_call").inc()
            return success
        except Exception as exc:
            logger.error(
                "HTTP call to device service failed",
                extra={
                    "device_type": device_type,
                    "device_id": device_id,
                    "command": command,
                    "error": str(exc),
                },
            )
            scripts_errors_total.labels(type="http").inc()
            return False

    def _build_url(
        self, device_type: str, device_id: str, command: str
    ) -> str:
        """Build the HTTP URL for a device command."""
        base_url = self._get_base_url(device_type)
        endpoint = self._get_endpoint(device_type, device_id, command)
        return f"{base_url}{endpoint}"

    def _get_base_url(self, device_type: str) -> str:
        """Get the base service URL for a device type."""
        urls = {
            "light": self._settings.LIGHT_SERVICE_URL,
            "gate": self._settings.GATES_SERVICE_URL,
            "camera": self._settings.CAMERAS_SERVICE_URL,
            "custom": self._settings.CUSTOM_DEVICES_SERVICE_URL,
        }
        return urls.get(device_type, "")

    def _get_endpoint(
        self, device_type: str, device_id: str, command: str
    ) -> str:
        """Get the API endpoint path for a device type and command."""
        prefixes = {
            "light": "/api/v1/lights",
            "gate": "/api/v1/gates",
            "camera": "/api/v1/cameras",
            "custom": "/api/v1/custom-devices",
        }
        prefix = prefixes.get(device_type, "")
        return f"{prefix}/{device_id}/{command}"
