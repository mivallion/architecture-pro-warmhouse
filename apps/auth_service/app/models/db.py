"""SQLAlchemy 2.0 ORM models for the identity schema."""

import uuid as _uuid
from datetime import datetime

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Base for all ORM models."""

    pass


class UserDB(Base):
    """ORM model for the users table."""

    __tablename__ = "users"
    __table_args__ = {"schema": "identity"}

    id: Mapped[_uuid.UUID] = mapped_column(
        primary_key=True,
        default=_uuid.uuid4,
        server_default=func.gen_random_uuid(),
    )
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class HouseDB(Base):
    """ORM model for the houses table."""

    __tablename__ = "houses"
    __table_args__ = {"schema": "identity"}

    id: Mapped[_uuid.UUID] = mapped_column(
        primary_key=True,
        default=_uuid.uuid4,
        server_default=func.gen_random_uuid(),
    )
    owner_id: Mapped[_uuid.UUID] = mapped_column(nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    address: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class RefreshTokenDB(Base):
    """ORM model for the refresh_tokens table."""

    __tablename__ = "refresh_tokens"
    __table_args__ = {"schema": "identity"}

    hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[_uuid.UUID] = mapped_column(nullable=False)
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class HouseModuleDB(Base):
    """ORM model for the house_modules table."""

    __tablename__ = "house_modules"
    __table_args__ = {"schema": "identity"}

    id: Mapped[_uuid.UUID] = mapped_column(
        primary_key=True,
        default=_uuid.uuid4,
        server_default=func.gen_random_uuid(),
    )
    house_id: Mapped[_uuid.UUID] = mapped_column(nullable=False)
    module_type: Mapped[str] = mapped_column(String(50), nullable=False)
    is_active: Mapped[bool] = mapped_column(default=True, server_default="true")
    activated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
