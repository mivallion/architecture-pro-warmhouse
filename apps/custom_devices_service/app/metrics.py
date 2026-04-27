"""Prometheus metrics for Custom Devices Service."""

from prometheus_client import Counter
from prometheus_fastapi_instrumentator import Instrumentator
from fastapi import FastAPI

# Custom metrics
custom_devices_commands_total = Counter(
    "custom_devices_commands_total",
    "Total number of custom device control commands issued",
    labelnames=["command"],
)

custom_devices_telemetry_received_total = Counter(
    "custom_devices_telemetry_received_total",
    "Total number of telemetry messages received",
)

custom_devices_errors_total = Counter(
    "custom_devices_errors_total",
    "Total number of errors encountered",
    labelnames=["type"],
)


def init_metrics(app: FastAPI) -> None:
    """Initialize Prometheus metrics and expose /metrics endpoint."""
    instrumentator = Instrumentator(
        should_group_status_codes=True,
        should_ignore_untemplated=False,
        should_respect_env_var=True,
        should_instrument_requests_inprogress=True,
        excluded_handlers=["/metrics", "/health"],
    )
    instrumentator.instrument(app).expose(app, endpoint="/metrics")
