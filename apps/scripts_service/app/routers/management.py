"""Scripts Management router — CRUD operations."""

import logging

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_usecase, get_user_id_from_header
from app.metrics import scripts_errors_total
from app.models.dto import (
    CreateScriptRequest,
    ScriptResponse,
    UpdateScriptRequest,
)
from app.repository.interface import ScriptNotFoundError
from app.usecase.scripts_usecase import ScriptsUsecaseImpl

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/scripts", tags=["Scripts Management"])


@router.post(
    "/",
    response_model=ScriptResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_script(
    body: CreateScriptRequest,
    user_id: str = Depends(get_user_id_from_header),
    usecase: ScriptsUsecaseImpl = Depends(get_usecase),
) -> ScriptResponse:
    """Create a new script."""
    try:
        return await usecase.create_script(
            user_id=user_id,
            house_id=body.house_id,
            name=body.name,
            content=body.content,
            is_active=body.is_active,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )
    except Exception as exc:
        logger.error("Failed to create script", extra={"error": str(exc)})
        scripts_errors_total.labels(type="validation").inc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create script",
        ) from exc


@router.put(
    "/{script_id}",
    response_model=ScriptResponse,
)
async def update_script(
    script_id: str,
    body: UpdateScriptRequest,
    user_id: str = Depends(get_user_id_from_header),
    usecase: ScriptsUsecaseImpl = Depends(get_usecase),
) -> ScriptResponse:
    """Update an existing script."""
    try:
        return await usecase.update_script(
            user_id=user_id,
            script_id=script_id,
            name=body.name,
            content=body.content,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )
    except ScriptNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Script '{script_id}' not found",
        )
    except Exception as exc:
        logger.error("Failed to update script", extra={"error": str(exc)})
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update script",
        ) from exc


@router.delete("/{script_id}")
async def delete_script(
    script_id: str,
    user_id: str = Depends(get_user_id_from_header),
    usecase: ScriptsUsecaseImpl = Depends(get_usecase),
) -> dict:
    """Delete a script."""
    try:
        await usecase.delete_script(user_id=user_id, script_id=script_id)
        return {"message": f"Script '{script_id}' deleted successfully"}
    except ScriptNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Script '{script_id}' not found",
        )
    except Exception as exc:
        logger.error("Failed to delete script", extra={"error": str(exc)})
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete script",
        ) from exc


@router.post(
    "/{script_id}/activate",
    response_model=ScriptResponse,
)
async def activate_script(
    script_id: str,
    usecase: ScriptsUsecaseImpl = Depends(get_usecase),
) -> ScriptResponse:
    """Activate a script."""
    try:
        return await usecase.activate_script(script_id=script_id)
    except ScriptNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Script '{script_id}' not found",
        )
    except Exception as exc:
        logger.error("Failed to activate script", extra={"error": str(exc)})
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to activate script",
        ) from exc


@router.post(
    "/{script_id}/deactivate",
    response_model=ScriptResponse,
)
async def deactivate_script(
    script_id: str,
    usecase: ScriptsUsecaseImpl = Depends(get_usecase),
) -> ScriptResponse:
    """Deactivate a script."""
    try:
        return await usecase.deactivate_script(script_id=script_id)
    except ScriptNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Script '{script_id}' not found",
        )
    except Exception as exc:
        logger.error("Failed to deactivate script", extra={"error": str(exc)})
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to deactivate script",
        ) from exc
