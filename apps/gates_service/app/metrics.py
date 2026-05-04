"""Prometheus metrics for Gates Service."""

from prometheus_client import Counter, generate_latest
from prometheus_fastapi_instrumentator import Instrumentator
from fastapi import FastAPI
from starlette.requests import Request
from starlette.responses import Response

# Custom metrics
gates_commands_total = Counter(
    "gates_commands_total",
    "Total number of gate control commands issued",
    labelnames=["command"],
)

gates_telemetry_received_total = Counter(
    "gates_telemetry_received_total",
    "Total number of telemetry messages received",
)

gates_errors_total = Counter(
    "gates_errors_total",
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
