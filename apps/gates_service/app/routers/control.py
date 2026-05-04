"""Gate Control router — open/close/lock/unlock commands."""

import logging

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_usecase, get_user_id_from_header
from app.metrics import gates_errors_total
from app.models.dto import CommandResponse, GateStatusResponse, OpenGateRequest
from app.repository.interface import DeviceNotFoundError
from app.usecase.gates_usecase import GatesUsecaseImpl

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/gates", tags=["Gates Control"])


@router.post(
    "/{device_id}/open",
    response_model=CommandResponse,
)
async def open_gate(
    device_id: str,
    body: OpenGateRequest,
    user_id: str = Depends(get_user_id_from_header),
    usecase: GatesUsecaseImpl = Depends(get_usecase),
) -> CommandResponse:
    """Send open command to a gate."""
    try:
        return await usecase.open(
            user_id=user_id,
            device_id=device_id,
            force=body.force,
        )
    except DeviceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device '{device_id}' not found",
        )
    except Exception as exc:
        logger.error("Failed to open gate", extra={"error": str(exc)})
        gates_errors_total.labels(type="nats").inc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send open command",
        ) from exc


@router.post(
    "/{device_id}/close",
    response_model=CommandResponse,
)
async def close_gate(
    device_id: str,
    user_id: str = Depends(get_user_id_from_header),
    usecase: GatesUsecaseImpl = Depends(get_usecase),
) -> CommandResponse:
    """Send close command to a gate."""
    try:
        return await usecase.close(user_id=user_id, device_id=device_id)
    except DeviceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device '{device_id}' not found",
        )
    except Exception as exc:
        logger.error("Failed to close gate", extra={"error": str(exc)})
        gates_errors_total.labels(type="nats").inc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send close command",
        ) from exc


@router.post(
    "/{device_id}/lock",
    response_model=CommandResponse,
)
async def lock_gate(
    device_id: str,
    user_id: str = Depends(get_user_id_from_header),
    usecase: GatesUsecaseImpl = Depends(get_usecase),
) -> CommandResponse:
    """Send lock command to a gate."""
    try:
        return await usecase.lock(user_id=user_id, device_id=device_id)
    except DeviceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device '{device_id}' not found",
        )
    except Exception as exc:
        logger.error("Failed to lock gate", extra={"error": str(exc)})
        gates_errors_total.labels(type="nats").inc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send lock command",
        ) from exc


@router.post(
    "/{device_id}/unlock",
    response_model=CommandResponse,
)
async def unlock_gate(
    device_id: str,
    user_id: str = Depends(get_user_id_from_header),
    usecase: GatesUsecaseImpl = Depends(get_usecase),
) -> CommandResponse:
    """Send unlock command to a gate."""
    try:
        return await usecase.unlock(user_id=user_id, device_id=device_id)
    except DeviceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device '{device_id}' not found",
        )
    except Exception as exc:
        logger.error("Failed to unlock gate", extra={"error": str(exc)})
        gates_errors_total.labels(type="nats").inc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send unlock command",
        ) from exc


@router.get(
    "/{device_id}/status",
    response_model=GateStatusResponse,
)
async def get_status(
    device_id: str,
    user_id: str = Depends(get_user_id_from_header),
    usecase: GatesUsecaseImpl = Depends(get_usecase),
) -> GateStatusResponse:
    """Get current status of a gate device."""
    try:
        return await usecase.get_status(user_id=user_id, device_id=device_id)
    except DeviceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device '{device_id}' not found",
        )
    except Exception as exc:
        logger.error("Failed to get gate status", extra={"error": str(exc)})
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get gate status",
        ) from exc
