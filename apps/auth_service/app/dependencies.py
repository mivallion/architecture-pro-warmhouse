"""Shared FastAPI dependency providers."""

from typing import AsyncGenerator

from fastapi import Depends, Header, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings
from app.repository.sqlalchemy_repo import AuthRepositoryImpl
from app.usecase.auth_usecase import AuthUsecaseImpl


async def get_user_id_from_header(
    x_user_id: str = Header(..., alias="X-User-Id"),
) -> str:
    """Extract user ID from X-User-Id header."""
    if not x_user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="X-User-Id header is required",
        )
    return x_user_id


async def get_db_session(
    request: Request,
) -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency: yields an async DB session per request."""
    factory = request.app.state.session_factory
    async with factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

async def get_settings(request: Request) -> Settings:
    """FastAPI dependency: get the app-level settings."""
    return request.app.state.settings


async def get_usecase(
    session: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
) -> AuthUsecaseImpl:
    """FastAPI dependency: build usecase with current DB session."""
    repo = AuthRepositoryImpl(session)
    return AuthUsecaseImpl(repo=repo, settings=settings)
