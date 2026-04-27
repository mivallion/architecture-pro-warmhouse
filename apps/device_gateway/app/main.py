"""Device Gateway Service — FastAPI application entry point."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import Settings
from app.logging_config import setup_logging
from app.metrics import init_metrics
from app.subscriber.commands_subscriber import CommandsSubscriber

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
        "Starting Device Gateway Service",
        extra={
            "port": settings.SERVICE_PORT,
            "log_level": settings.LOG_LEVEL,
            "log_format": settings.LOG_FORMAT,
        },
    )

    # Initialize and start commands subscriber
    subscriber = CommandsSubscriber(
        nc_url=settings.NATS_URL,
        subject=settings.NATS_SUBJECT,
        queue_group=settings.NATS_QUEUE_GROUP,
        mock_api_url=settings.MOCK_API_URL,
    )
    await subscriber.start()
    app.state.subscriber = subscriber

    logger.info("Device Gateway Service started successfully")
    yield

    # Shutdown
    logger.info("Shutting down Device Gateway Service")

    if hasattr(app.state, "subscriber"):
        await app.state.subscriber.stop()

    logger.info("Device Gateway Service stopped")


# ── Application ─────────────────────────────────────────────────────────

app = FastAPI(
    title="Device Gateway Service",
    version="1.0.0",
    lifespan=lifespan,
)
init_metrics(app)



# ── Health endpoint ─────────────────────────────────────────────────────


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "service": "device-gateway"}
