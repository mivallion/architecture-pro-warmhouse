"""Auth router — login, refresh, logout, token introspection."""

import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.dependencies import get_usecase, get_user_id_from_header
from app.metrics import auth_errors_total
from app.models.dto import (
    IntrospectRequest,
    IntrospectResponse,
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
)
from app.usecase.auth_usecase import AuthUsecaseImpl

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/auth", tags=["Auth"])


@router.post(
    "/login",
    response_model=TokenResponse,
)
async def login(
    body: LoginRequest,
    usecase: AuthUsecaseImpl = Depends(get_usecase),
) -> TokenResponse:
    """Authenticate user and return JWT tokens."""
    try:
        return await usecase.login(email=body.email, password=body.password)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
        )
    except Exception as exc:
        logger.error("Failed to login", extra={"error": str(exc)})
        auth_errors_total.labels(type="auth").inc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from exc


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register(
    body: RegisterRequest,
    usecase: AuthUsecaseImpl = Depends(get_usecase),
) -> TokenResponse:
    """Self-register a new user and return JWT tokens."""
    try:
        return await usecase.register(email=body.email, password=body.password, name=body.name)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )
    except Exception as exc:
        logger.error("Failed to register", extra={"error": str(exc)})
        auth_errors_total.labels(type="auth").inc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from exc


@router.post(
    "/refresh",
    response_model=TokenResponse,
)
async def refresh(
    body: RefreshRequest,
    usecase: AuthUsecaseImpl = Depends(get_usecase),
) -> TokenResponse:
    """Refresh an access token using a refresh token."""
    try:
        return await usecase.refresh_token(body.refresh_token)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
        )
    except Exception as exc:
        logger.error("Failed to refresh token", extra={"error": str(exc)})
        auth_errors_total.labels(type="auth").inc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from exc


@router.post("/logout")
async def logout(
    user_id: str = Depends(get_user_id_from_header),
    usecase: AuthUsecaseImpl = Depends(get_usecase),
    body: RefreshRequest = None,
) -> dict:
    """Log out by invalidating the refresh token."""
    try:
        refresh_token_str = body.refresh_token if body else ""
        await usecase.logout(user_id=UUID(user_id), refresh_token_str=refresh_token_str)
    except Exception as exc:
        logger.error("Failed to logout", extra={"error": str(exc)})
    return {"message": "Logged out successfully"}


@router.post(
    "/introspect",
    response_model=IntrospectResponse,
)
async def introspect(
    body: IntrospectRequest,
    response: Response,
    usecase: AuthUsecaseImpl = Depends(get_usecase),
) -> IntrospectResponse:
    try:
        result = await usecase.introspect(body.token)
        if result.active and result.user_id:
            response.headers["X-User-Id"] = str(result.user_id)
        return result
    except Exception as exc:
        logger.error("Failed to introspect token", extra={"error": str(exc)})
        return IntrospectResponse(active=False)
