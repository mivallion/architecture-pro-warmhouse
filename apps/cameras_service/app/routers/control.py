"""Camera Control router — start-recording/stop-recording commands."""

import logging

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_usecase, get_user_id_from_header
from app.metrics import cameras_errors_total
from app.models.dto import CameraStatusResponse, CommandResponse
from app.repository.interface import DeviceNotFoundError
from app.usecase.cameras_usecase import CamerasUsecaseImpl

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/cameras", tags=["Cameras Control"])


@router.post(
    "/{device_id}/start-recording",
    response_model=CommandResponse,
)
async def start_recording(
    device_id: str,
    user_id: str = Depends(get_user_id_from_header),
    usecase: CamerasUsecaseImpl = Depends(get_usecase),
) -> CommandResponse:
    """Send start-recording command to a camera."""
    try:
        return await usecase.start_recording(
            user_id=user_id,
            device_id=device_id,
        )
    except DeviceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device '{device_id}' not found",
        )
    except Exception as exc:
        logger.error("Failed to start recording", extra={"error": str(exc)})
        cameras_errors_total.labels(type="nats").inc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send start-recording command",
        ) from exc


@router.post(
    "/{device_id}/stop-recording",
    response_model=CommandResponse,
)
async def stop_recording(
    device_id: str,
    user_id: str = Depends(get_user_id_from_header),
    usecase: CamerasUsecaseImpl = Depends(get_usecase),
) -> CommandResponse:
    """Send stop-recording command to a camera."""
    try:
        return await usecase.stop_recording(
            user_id=user_id,
            device_id=device_id,
        )
    except DeviceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device '{device_id}' not found",
        )
    except Exception as exc:
        logger.error("Failed to stop recording", extra={"error": str(exc)})
        cameras_errors_total.labels(type="nats").inc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send stop-recording command",
        ) from exc


@router.get(
    "/{device_id}/status",
    response_model=CameraStatusResponse,
)
async def get_status(
    device_id: str,
    user_id: str = Depends(get_user_id_from_header),
    usecase: CamerasUsecaseImpl = Depends(get_usecase),
) -> CameraStatusResponse:
    """Get current status of a camera device."""
    try:
        return await usecase.get_status(user_id=user_id, device_id=device_id)
    except DeviceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device '{device_id}' not found",
        )
    except Exception as exc:
        logger.error("Failed to get camera status", extra={"error": str(exc)})
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get camera status",
        ) from exc
