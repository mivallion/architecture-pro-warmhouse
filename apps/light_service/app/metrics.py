"""Prometheus metrics for Light Service."""

from prometheus_client import Counter
from prometheus_fastapi_instrumentator import Instrumentator
from fastapi import FastAPI

# Custom metrics
lights_commands_total = Counter(
    "lights_commands_total",
    "Total number of light control commands issued",
    labelnames=["command"],
)

lights_telemetry_received_total = Counter(
    "lights_telemetry_received_total",
    "Total number of telemetry messages received",
)

lights_errors_total = Counter(
    "lights_errors_total",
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
