"""Light Management router — CRUD operations."""

import logging

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_usecase, get_user_id_from_header
from app.metrics import lights_errors_total
from app.models.dto import (
    AssignToHouseRequest,
    CreateLightRequest,
    LightResponse,
    UpdateLightRequest,
)
from app.repository.interface import DeviceNotFoundError
from app.usecase.light_usecase import LightUsecaseImpl

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/lights", tags=["Lights Management"])


@router.post(
    "/",
    response_model=LightResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_device(
    body: CreateLightRequest,
    user_id: str = Depends(get_user_id_from_header),
    usecase: LightUsecaseImpl = Depends(get_usecase),
) -> LightResponse:
    """Create a new light device."""
    try:
        return await usecase.create_device(
            user_id=user_id,
            house_id=body.house_id,
            name=body.name,
            device_type=body.device_type,
        )
    except Exception as exc:
        logger.error("Failed to create device", extra={"error": str(exc)})
        lights_errors_total.labels(type="validation").inc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create device",
        ) from exc


@router.put(
    "/{device_id}",
    response_model=LightResponse,
)
async def update_device(
    device_id: str,
    body: UpdateLightRequest,
    user_id: str = Depends(get_user_id_from_header),
    usecase: LightUsecaseImpl = Depends(get_usecase),
) -> LightResponse:
    """Update an existing light device."""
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
    usecase: LightUsecaseImpl = Depends(get_usecase),
) -> dict:
    """Delete a light device."""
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
    response_model=LightResponse,
)
async def assign_to_house(
    device_id: str,
    body: AssignToHouseRequest,
    user_id: str = Depends(get_user_id_from_header),
    usecase: LightUsecaseImpl = Depends(get_usecase),
) -> LightResponse:
    """Assign a light to a house."""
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
