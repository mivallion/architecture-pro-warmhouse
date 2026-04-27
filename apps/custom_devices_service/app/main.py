"""Custom Devices Service — FastAPI application entry point."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.config import Settings
from app.logging_config import setup_logging
from app.metrics import init_metrics
from app.nats.publisher import NATSPublisher
from app.repository.interface import DeviceNotFoundError
from app.repository.sqlalchemy_repo import CustomDevicesRepositoryImpl
from app.routers import control_router, management_router, query_router
from app.subscriber.telemetry_subscriber import CustomDevicesTelemetrySubscriber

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
        "Starting Custom Devices Service",
        extra={
            "port": settings.SERVICE_PORT,
            "log_level": settings.LOG_LEVEL,
            "log_format": settings.LOG_FORMAT,
        },
    )

    # Init DB engine and session factory
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=False,
        pool_size=10,
        max_overflow=20,
    )
    session_factory = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    app.state.session_factory = session_factory
    app.state.engine = engine

    # Initialize NATS publisher
    publisher = NATSPublisher(
        nc_url=settings.NATS_URL,
        subject=settings.NATS_COMMANDS_SUBJECT,
    )
    await publisher.connect()
    app.state.publisher = publisher

    # Initialize and start telemetry subscriber
    subscriber = CustomDevicesTelemetrySubscriber(
        session_factory=session_factory,
        nc_url=settings.NATS_URL,
        subject=settings.NATS_TELEMETRY_SUBJECT,
        queue_group=settings.NATS_QUEUE_GROUP,
    )
    await subscriber.start()
    app.state.subscriber = subscriber

    logger.info("Custom Devices Service started successfully")
    yield

    # Shutdown
    logger.info("Shutting down Custom Devices Service")

    if hasattr(app.state, "publisher"):
        await app.state.publisher.close()

    if hasattr(app.state, "subscriber"):
        await app.state.subscriber.stop()

    if hasattr(app.state, "engine"):
        await app.state.engine.dispose()

    logger.info("Custom Devices Service stopped")


# ── Application ─────────────────────────────────────────────────────────

app = FastAPI(
    title="Custom Devices Service",
    version="1.0.0",
    lifespan=lifespan,
)

init_metrics(app)

# Include routers
app.include_router(management_router)
app.include_router(control_router)
app.include_router(query_router)


# ── Health endpoint ─────────────────────────────────────────────────────


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "service": "custom_devices"}


# ── Exception handlers ──────────────────────────────────────────────────


@app.exception_handler(DeviceNotFoundError)
async def device_not_found_handler(request: Request, exc: DeviceNotFoundError):
    """Handle DeviceNotFoundError with 404 response."""
    return JSONResponse(
        status_code=404,
        content={"detail": str(exc)},
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    """Handle unexpected errors with 500 response."""
    logger.exception("Unhandled exception")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )
