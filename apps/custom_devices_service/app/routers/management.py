"""Custom Device Management router — CRUD operations."""

import logging

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_usecase, get_user_id_from_header
from app.metrics import custom_devices_errors_total
from app.models.dto import (
    AssignToHouseRequest,
    CreateCustomDeviceRequest,
    CustomDeviceResponse,
    UpdateCustomDeviceRequest,
)
from app.repository.interface import DeviceNotFoundError
from app.usecase.custom_devices_usecase import CustomDevicesUsecaseImpl

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/custom-devices", tags=["Custom Devices Management"])


@router.post(
    "/",
    response_model=CustomDeviceResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_device(
    body: CreateCustomDeviceRequest,
    user_id: str = Depends(get_user_id_from_header),
    usecase: CustomDevicesUsecaseImpl = Depends(get_usecase),
) -> CustomDeviceResponse:
    """Create a new custom device."""
    try:
        return await usecase.create_device(
            user_id=user_id,
            house_id=body.house_id,
            name=body.name,
            protocol=body.protocol,
        )
    except Exception as exc:
        logger.error("Failed to create device", extra={"error": str(exc)})
        custom_devices_errors_total.labels(type="validation").inc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create device",
        ) from exc


@router.put(
    "/{device_id}",
    response_model=CustomDeviceResponse,
)
async def update_device(
    device_id: str,
    body: UpdateCustomDeviceRequest,
    user_id: str = Depends(get_user_id_from_header),
    usecase: CustomDevicesUsecaseImpl = Depends(get_usecase),
) -> CustomDeviceResponse:
    """Update an existing custom device."""
    try:
        return await usecase.update_device(
            user_id=user_id,
            device_id=device_id,
            name=body.name,
        )
    except DeviceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device '{device_id}' not found",
        )
    except Exception as exc:
        logger.error("Failed to update device", extra={"error": str(exc)})
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update device",
        ) from exc


@router.delete("/{device_id}")
async def delete_device(
    device_id: str,
    user_id: str = Depends(get_user_id_from_header),
    usecase: CustomDevicesUsecaseImpl = Depends(get_usecase),
) -> dict:
    """Delete a custom device."""
    try:
        await usecase.delete_device(user_id=user_id, device_id=device_id)
        return {"message": f"Device '{device_id}' deleted successfully"}
    except DeviceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device '{device_id}' not found",
        )
    except Exception as exc:
        logger.error("Failed to delete device", extra={"error": str(exc)})
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete device",
        ) from exc


@router.post(
    "/{device_id}/assign",
    response_model=CustomDeviceResponse,
)
async def assign_to_house(
    device_id: str,
    body: AssignToHouseRequest,
    user_id: str = Depends(get_user_id_from_header),
    usecase: CustomDevicesUsecaseImpl = Depends(get_usecase),
) -> CustomDeviceResponse:
    """Assign a custom device to a house."""
    try:
        return await usecase.assign_to_house(
            user_id=user_id,
            device_id=device_id,
            house_id=body.house_id,
        )
    except DeviceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device '{device_id}' not found",
        )
    except Exception as exc:
        logger.error(
            "Failed to assign device to house", extra={"error": str(exc)}
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to assign device to house",
        ) from exc
