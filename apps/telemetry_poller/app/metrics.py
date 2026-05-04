"""Prometheus metrics for Telemetry Poller."""

from prometheus_client import Counter
from prometheus_fastapi_instrumentator import Instrumentator
from fastapi import FastAPI

# Custom metrics
poller_polls_total = Counter(
    "poller_polls_total",
    "Total polls executed",
    labelnames=["device_type"],
)

poller_poll_errors_total = Counter(
    "poller_poll_errors_total",
    "Poll errors",
    labelnames=["device_type"],
)


def init_metrics(app: FastAPI) -> None:
    """Initialize Prometheus metrics and expose /metrics endpoint."""
    instrumentator = Instrumentator(
        should_group_status_codes=True,
        should_ignore_untemplated=False,
        should_respect_env_var=False,
        should_instrument_requests_inprogress=True,
        excluded_handlers=["/metrics", "/health"],
    )
    instrumentator.instrument(app).expose(app, endpoint="/metrics")
