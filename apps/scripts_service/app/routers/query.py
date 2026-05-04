"""Scripts Query router — list/get scripts."""

import logging

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.dependencies import get_usecase, get_user_id_from_header
from app.models.dto import ScriptResponse
from app.repository.interface import ScriptNotFoundError
from app.usecase.scripts_usecase import ScriptsUsecaseImpl

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/scripts", tags=["Scripts Query"])


@router.get("/", response_model=list[ScriptResponse])
async def list_by_house(
    house_id: str = Query(..., description="House ID to filter scripts by"),
    user_id: str = Depends(get_user_id_from_header),
    usecase: ScriptsUsecaseImpl = Depends(get_usecase),
) -> list[ScriptResponse]:
    """List all scripts belonging to a house."""
    try:
        return await usecase.list_by_house(user_id=user_id, house_id=house_id)
    except Exception as exc:
        logger.error("Failed to list scripts", extra={"error": str(exc)})
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list scripts",
        ) from exc


@router.get("/{script_id}", response_model=ScriptResponse)
async def get_by_id(
    script_id: str,
    usecase: ScriptsUsecaseImpl = Depends(get_usecase),
) -> ScriptResponse:
    """Get a script by ID."""
    try:
        return await usecase.get_by_id(script_id=script_id)
    except ScriptNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Script '{script_id}' not found",
        )
    except Exception as exc:
        logger.error("Failed to get script", extra={"error": str(exc)})
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get script",
        ) from exc
