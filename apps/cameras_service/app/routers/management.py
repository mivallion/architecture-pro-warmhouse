"""Camera Management router — CRUD operations."""

import logging

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_usecase, get_user_id_from_header
from app.metrics import cameras_errors_total
from app.models.dto import (
    AssignToHouseRequest,
    CameraResponse,
    CreateCameraRequest,
    UpdateCameraRequest,
)
from app.repository.interface import DeviceNotFoundError
from app.usecase.cameras_usecase import CamerasUsecaseImpl

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/cameras", tags=["Cameras Management"])


@router.post(
    "/",
    response_model=CameraResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_device(
    body: CreateCameraRequest,
    user_id: str = Depends(get_user_id_from_header),
    usecase: CamerasUsecaseImpl = Depends(get_usecase),
) -> CameraResponse:
    """Create a new camera device."""
    try:
        return await usecase.create_device(
            user_id=user_id,
            house_id=body.house_id,
            name=body.name,
        )
    except Exception as exc:
        logger.error("Failed to create device", extra={"error": str(exc)})
        cameras_errors_total.labels(type="validation").inc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create device",
        ) from exc


@router.put(
    "/{device_id}",
    response_model=CameraResponse,
)
async def update_device(
    device_id: str,
    body: UpdateCameraRequest,
    user_id: str = Depends(get_user_id_from_header),
    usecase: CamerasUsecaseImpl = Depends(get_usecase),
) -> CameraResponse:
    """Update an existing camera device."""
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
    usecase: CamerasUsecaseImpl = Depends(get_usecase),
) -> dict:
    """Delete a camera device."""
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
    response_model=CameraResponse,
)
async def assign_to_house(
    device_id: str,
    body: AssignToHouseRequest,
    user_id: str = Depends(get_user_id_from_header),
    usecase: CamerasUsecaseImpl = Depends(get_usecase),
) -> CameraResponse:
    """Assign a camera to a house."""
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
