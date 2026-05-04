"""Prometheus metrics for Device Gateway Service."""

from prometheus_client import Counter
from prometheus_fastapi_instrumentator import Instrumentator
from fastapi import FastAPI

# Custom metrics
gateway_commands_forwarded_total = Counter(
    "gateway_commands_forwarded_total",
    "Commands forwarded to external APIs",
    labelnames=["device_type"],
)

gateway_forward_errors_total = Counter(
    "gateway_forward_errors_total",
    "Command forwarding errors",
    labelnames=["device_type"],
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
