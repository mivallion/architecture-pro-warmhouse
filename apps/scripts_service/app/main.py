"""Scripts Service — FastAPI application entry point."""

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
from app.http_client import DeviceHTTPClient
from app.logging_config import setup_logging
from app.metrics import init_metrics
from app.repository.interface import ScriptNotFoundError
from app.routers import management_router, query_router
from app.worker.scripts_worker import ScriptsWorker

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
        "Starting Scripts Service",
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

    # Initialize HTTP client
    http_client = DeviceHTTPClient(settings)
    await http_client.start()
    app.state.http_client = http_client

    # Initialize and start Scripts Worker
    worker = ScriptsWorker(
        session_factory=session_factory,
        http_client=http_client,
        settings=settings,
    )
    await worker.start()
    app.state.worker = worker

    logger.info("Scripts Service started successfully")
    yield

    # Shutdown
    logger.info("Shutting down Scripts Service")

    if hasattr(app.state, "worker"):
        await app.state.worker.stop()

    if hasattr(app.state, "http_client"):
        await app.state.http_client.stop()

    if hasattr(app.state, "engine"):
        await app.state.engine.dispose()

    logger.info("Scripts Service stopped")


# ── Application ─────────────────────────────────────────────────────────

app = FastAPI(
    title="Scripts Service",
    version="1.0.0",
    lifespan=lifespan,
)

init_metrics(app)

# Include routers
app.include_router(management_router)
app.include_router(query_router)


# ── Health endpoint ─────────────────────────────────────────────────────


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "service": "scripts"}


# ── Exception handlers ──────────────────────────────────────────────────


@app.exception_handler(ScriptNotFoundError)
async def script_not_found_handler(
    request: Request, exc: ScriptNotFoundError
):
    """Handle ScriptNotFoundError with 404 response."""
    return JSONResponse(
        status_code=404,
        content={"detail": str(exc)},
    )


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    """Handle ValueError with 400 response."""
    return JSONResponse(
        status_code=400,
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
