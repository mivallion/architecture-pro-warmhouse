"""SQLAlchemy 2.0 ORM models for the gates schema."""

import uuid as _uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Base for all ORM models."""

    pass


class GateDB(Base):
    """ORM model for the gates table."""

    __tablename__ = "gates"
    __table_args__ = {"schema": "gates"}

    device_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    user_id: Mapped[str] = mapped_column(String(36), nullable=False)
    house_id: Mapped[str] = mapped_column(String(36), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    is_open: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_locked: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    last_command: Mapped[str | None] = mapped_column(String(50), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class CommandLogDB(Base):
    """ORM model for the gates_command_log table."""

    __tablename__ = "gates_command_log"
    __table_args__ = {"schema": "gates"}

    id: Mapped[_uuid.UUID] = mapped_column(
        primary_key=True,
        default=_uuid.uuid4,
        server_default=func.gen_random_uuid(),
    )
    device_id: Mapped[str] = mapped_column(String(36), nullable=False)
    user_id: Mapped[str] = mapped_column(String(36), nullable=False)
    house_id: Mapped[str] = mapped_column(String(36), nullable=False)
    command: Mapped[str] = mapped_column(String(50), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="pending")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class GateTelemetryDB(Base):
    """ORM model for the gates_telemetry history table."""

    __tablename__ = "gates_telemetry"
    __table_args__ = {"schema": "gates"}

    id: Mapped[_uuid.UUID] = mapped_column(
        primary_key=True,
        default=_uuid.uuid4,
        server_default=func.gen_random_uuid(),
    )
    device_id: Mapped[str] = mapped_column(String(36), nullable=False)
    is_open: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    is_locked: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
