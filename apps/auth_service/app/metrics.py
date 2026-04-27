"""Prometheus metrics for Auth Service."""

from prometheus_client import Counter
from prometheus_fastapi_instrumentator import Instrumentator
from fastapi import FastAPI

# Custom metrics
auth_login_total = Counter(
    "auth_login_total",
    "Total login attempts",
)

auth_login_errors_total = Counter(
    "auth_login_errors_total",
    "Failed login attempts",
)

auth_errors_total = Counter(
    "auth_errors_total",
    "Total errors",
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
