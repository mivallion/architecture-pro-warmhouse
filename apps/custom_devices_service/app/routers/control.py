"""Custom Device Control router — send command and get status."""

import logging

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_usecase, get_user_id_from_header
from app.metrics import custom_devices_errors_total
from app.models.dto import CommandResponse, CustomDeviceStatusResponse, SendCommandRequest
from app.repository.interface import DeviceNotFoundError
from app.usecase.custom_devices_usecase import CustomDevicesUsecaseImpl

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/custom-devices", tags=["Custom Devices Control"])


@router.post(
    "/{device_id}/command",
    response_model=CommandResponse,
)
async def send_command(
    device_id: str,
    body: SendCommandRequest,
    user_id: str = Depends(get_user_id_from_header),
    usecase: CustomDevicesUsecaseImpl = Depends(get_usecase),
) -> CommandResponse:
    """Send a generic command to a custom device."""
    try:
        return await usecase.send_command(
            user_id=user_id,
            device_id=device_id,
            command=body.command,
            params=body.params,
        )
    except DeviceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device '{device_id}' not found",
        )
    except Exception as exc:
        logger.error("Failed to send command", extra={"error": str(exc)})
        custom_devices_errors_total.labels(type="nats").inc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send command",
        ) from exc


@router.get(
    "/{device_id}/status",
    response_model=CustomDeviceStatusResponse,
)
async def get_status(
    device_id: str,
    user_id: str = Depends(get_user_id_from_header),
    usecase: CustomDevicesUsecaseImpl = Depends(get_usecase),
) -> CustomDeviceStatusResponse:
    """Get current status of a custom device."""
    try:
        return await usecase.get_status(user_id=user_id, device_id=device_id)
    except DeviceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device '{device_id}' not found",
        )
    except Exception as exc:
        logger.error("Failed to get device status", extra={"error": str(exc)})
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get device status",
        ) from exc
