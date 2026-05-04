"""Light Control router — turn-on/turn-off/brightness commands."""

import logging

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_usecase, get_user_id_from_header
from app.metrics import lights_errors_total
from app.models.dto import CommandResponse, LightStatusResponse, SetBrightnessRequest
from app.repository.interface import DeviceNotFoundError
from app.usecase.light_usecase import LightUsecaseImpl

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/lights", tags=["Lights Control"])


@router.post(
    "/{device_id}/turn-on",
    response_model=CommandResponse,
)
async def turn_on(
    device_id: str,
    body: SetBrightnessRequest = SetBrightnessRequest(),
    user_id: str = Depends(get_user_id_from_header),
    usecase: LightUsecaseImpl = Depends(get_usecase),
) -> CommandResponse:
    """Turn on a light with optional brightness."""
    try:
        return await usecase.turn_on(
            user_id=user_id,
            device_id=device_id,
            brightness=body.brightness,
        )
    except DeviceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device '{device_id}' not found",
        )
    except Exception as exc:
        logger.error("Failed to turn on light", extra={"error": str(exc)})
        lights_errors_total.labels(type="nats").inc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send turn-on command",
        ) from exc


@router.post(
    "/{device_id}/turn-off",
    response_model=CommandResponse,
)
async def turn_off(
    device_id: str,
    user_id: str = Depends(get_user_id_from_header),
    usecase: LightUsecaseImpl = Depends(get_usecase),
) -> CommandResponse:
    """Turn off a light."""
    try:
        return await usecase.turn_off(user_id=user_id, device_id=device_id)
    except DeviceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device '{device_id}' not found",
        )
    except Exception as exc:
        logger.error("Failed to turn off light", extra={"error": str(exc)})
        lights_errors_total.labels(type="nats").inc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send turn-off command",
        ) from exc


@router.post(
    "/{device_id}/brightness",
    response_model=CommandResponse,
)
async def set_brightness(
    device_id: str,
    body: SetBrightnessRequest,
    user_id: str = Depends(get_user_id_from_header),
    usecase: LightUsecaseImpl = Depends(get_usecase),
) -> CommandResponse:
    """Set brightness level of a light."""
    try:
        if body.brightness is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="brightness is required",
            )
        return await usecase.set_brightness(
            user_id=user_id,
            device_id=device_id,
            brightness=body.brightness,
        )
    except HTTPException:
        raise
    except DeviceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device '{device_id}' not found",
        )
    except Exception as exc:
        logger.error("Failed to set brightness", extra={"error": str(exc)})
        lights_errors_total.labels(type="nats").inc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send brightness command",
        ) from exc


@router.get(
    "/{device_id}/status",
    response_model=LightStatusResponse,
)
async def get_status(
    device_id: str,
    user_id: str = Depends(get_user_id_from_header),
    usecase: LightUsecaseImpl = Depends(get_usecase),
) -> LightStatusResponse:
    """Get current status of a light device."""
    try:
        return await usecase.get_status(user_id=user_id, device_id=device_id)
    except DeviceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device '{device_id}' not found",
        )
    except Exception as exc:
        logger.error("Failed to get light status", extra={"error": str(exc)})
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get light status",
        ) from exc
