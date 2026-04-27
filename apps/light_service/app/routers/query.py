"""Light Query router — list/search light devices."""

import logging

from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.dependencies import get_usecase, get_user_id_from_header
from app.models.dto import LightResponse, TelemetryEventResponse
from app.usecase.light_usecase import LightUsecaseImpl

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/lights", tags=["Lights Query"])


@router.get("/", response_model=list[LightResponse])
async def list_by_house(
    house_id: str = Query(..., description="House ID to filter lights by"),
    user_id: str = Depends(get_user_id_from_header),
    usecase: LightUsecaseImpl = Depends(get_usecase),
) -> list[LightResponse]:
    """List all light devices belonging to a house."""
    try:
        return await usecase.list_by_house(user_id=user_id, house_id=house_id)
    except Exception as exc:
        logger.error("Failed to list lights", extra={"error": str(exc)})
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list light devices",
        ) from exc


@router.get("/{device_id}/telemetry", response_model=list[TelemetryEventResponse])
async def get_telemetry(
    device_id: str,
    limit: int = Query(50, ge=1, le=1000),
    since: datetime | None = Query(None),
    user_id: str = Depends(get_user_id_from_header),
    usecase: LightUsecaseImpl = Depends(get_usecase),
) -> list[TelemetryEventResponse]:
    """Return recent telemetry readings for a light device."""
    try:
        events = await usecase.get_telemetry(
            device_id=device_id,
            limit=limit,
            since=since,
        )
        return [TelemetryEventResponse.model_validate(e) for e in events]
    except Exception as exc:
        logger.error("Failed to get telemetry", extra={"error": str(exc)})
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get telemetry",
        ) from exc
