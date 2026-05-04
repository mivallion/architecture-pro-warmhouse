"""Telemetry Poller — FastAPI application entry point."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import Settings
from app.logging_config import setup_logging
from app.metrics import init_metrics
from app.poller import TelemetryPoller

logger = logging.getLogger(__name__)

# ── Settings ────────────────────────────────────────────────────────────

settings = Settings()

# ── Lifespan ────────────────────────────────────────────────────────────


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: startup and shutdown logic."""
    # Startup
    setup_logging(settings)
    logger.info(
        "Starting Telemetry Poller Service",
        extra={
            "port": settings.SERVICE_PORT,
            "log_level": settings.LOG_LEVEL,
            "log_format": settings.LOG_FORMAT,
            "poll_interval": settings.POLL_INTERVAL_SECONDS,
        },
    )


    # Initialize and start the telemetry poller
    poller = TelemetryPoller(
        nc_url=settings.NATS_URL,
        mock_api_url=settings.MOCK_API_URL,
        poll_interval=settings.POLL_INTERVAL_SECONDS,
        device_ids_str=settings.DEVICE_IDS,
    )
    await poller.start()
    app.state.poller = poller

    logger.info("Telemetry Poller Service started successfully")
    yield

    # Shutdown
    logger.info("Shutting down Telemetry Poller Service")

    if hasattr(app.state, "poller"):
        await app.state.poller.stop()

    logger.info("Telemetry Poller Service stopped")


# ── Application ─────────────────────────────────────────────────────────

app = FastAPI(
    title="Telemetry Poller",
    version="1.0.0",
    lifespan=lifespan,
)
init_metrics(app)

# ── Health endpoint ─────────────────────────────────────────────────────


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "service": "telemetry-poller"}
