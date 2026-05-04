"""Users router — profile, house management."""

import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_usecase, get_user_id_from_header
from app.metrics import auth_errors_total
from app.models.dto import CreateHouseRequest, House, UserProfile
from app.usecase.auth_usecase import AuthUsecaseImpl

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/users", tags=["Users"])


@router.get(
    "/me",
    response_model=UserProfile,
)
async def get_profile(
    user_id: str = Depends(get_user_id_from_header),
    usecase: AuthUsecaseImpl = Depends(get_usecase),
) -> UserProfile:
    """Get the current user's profile."""
    try:
        return await usecase.get_profile(UUID(user_id))
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
    except Exception as exc:
        logger.error("Failed to get profile", extra={"error": str(exc)})
        auth_errors_total.labels(type="users").inc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get profile",
        ) from exc


@router.get(
    "/me/houses",
    response_model=list[House],
)
async def get_houses(
    user_id: str = Depends(get_user_id_from_header),
    usecase: AuthUsecaseImpl = Depends(get_usecase),
) -> list[House]:
    """List all houses owned by the current user."""
    try:
        return await usecase.get_houses(UUID(user_id))
    except Exception as exc:
        logger.error("Failed to get houses", extra={"error": str(exc)})
        auth_errors_total.labels(type="users").inc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get houses",
        ) from exc


@router.post(
    "/me/houses",
    response_model=House,
    status_code=status.HTTP_201_CREATED,
)
async def create_house(
    body: CreateHouseRequest,
    user_id: str = Depends(get_user_id_from_header),
    usecase: AuthUsecaseImpl = Depends(get_usecase),
) -> House:
    """Create a new house for the current user."""
    try:
        return await usecase.create_house(
            user_id=UUID(user_id), name=body.name, address=body.address
        )
    except Exception as exc:
        logger.error("Failed to create house", extra={"error": str(exc)})
        auth_errors_total.labels(type="users").inc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create house",
        ) from exc
