"""Prometheus metrics for Cameras Service."""

from prometheus_client import Counter
from prometheus_fastapi_instrumentator import Instrumentator
from fastapi import FastAPI

# Custom metrics
cameras_commands_total = Counter(
    "cameras_commands_total",
    "Total number of camera control commands issued",
    labelnames=["command"],
)

cameras_telemetry_received_total = Counter(
    "cameras_telemetry_received_total",
    "Total number of telemetry messages received",
)

cameras_errors_total = Counter(
    "cameras_errors_total",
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
