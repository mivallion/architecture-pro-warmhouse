"""Prometheus metrics for Scripts Service."""

from prometheus_client import Counter
from prometheus_fastapi_instrumentator import Instrumentator
from fastapi import FastAPI

# Custom metrics
scripts_executed_total = Counter(
    "scripts_executed_total",
    "Total number of script actions executed",
    labelnames=["status"],
)

scripts_conditions_evaluated_total = Counter(
    "scripts_conditions_evaluated_total",
    "Total number of script conditions evaluated",
)

scripts_errors_total = Counter(
    "scripts_errors_total",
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
