"""Modules router — catalog and house module management."""
import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_usecase, get_user_id_from_header
from app.metrics import auth_errors_total
from app.models.dto import (
    ActivateModuleRequest,
    HouseModule,
    ModuleCatalogResponse,
)
from app.usecase.auth_usecase import AuthUsecaseImpl

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["Modules"])


@router.get(
    "/modules",
    response_model=ModuleCatalogResponse,
)
async def get_module_catalog(
    usecase: AuthUsecaseImpl = Depends(get_usecase),
) -> ModuleCatalogResponse:
    """List all available module types (no authentication required)."""
    return await usecase.get_module_catalog()


@router.get(
    "/houses/{house_id}/modules",
    response_model=list[HouseModule],
)
async def get_house_modules(
    house_id: UUID,
    user_id: str = Depends(get_user_id_from_header),
    usecase: AuthUsecaseImpl = Depends(get_usecase),
) -> list[HouseModule]:
    """List active modules for a house."""
    try:
        return await usecase.get_house_modules(house_id)
    except Exception as exc:
        logger.error("Failed to list modules", extra={"error": str(exc)})
        auth_errors_total.labels(type="modules").inc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list modules",
        ) from exc


@router.post(
    "/houses/{house_id}/modules",
    response_model=HouseModule,
    status_code=status.HTTP_201_CREATED,
)
async def activate_module(
    house_id: UUID,
    body: ActivateModuleRequest,
    user_id: str = Depends(get_user_id_from_header),
    usecase: AuthUsecaseImpl = Depends(get_usecase),
) -> HouseModule:
    """Activate a module for a house."""
    try:
        return await usecase.activate_house_module(house_id, body.module_type)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )
    except Exception as exc:
        logger.error("Failed to activate module", extra={"error": str(exc)})
        auth_errors_total.labels(type="modules").inc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to activate module",
        ) from exc
