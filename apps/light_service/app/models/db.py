"""SQLAlchemy 2.0 ORM models for the light schema."""

import uuid as _uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Base for all ORM models."""

    pass


class LightDB(Base):
    """ORM model for the lights table."""

    __tablename__ = "lights"
    __table_args__ = {"schema": "light"}

    device_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    user_id: Mapped[str] = mapped_column(String(36), nullable=False)
    house_id: Mapped[str] = mapped_column(String(36), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    is_on: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    brightness: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    last_command: Mapped[str | None] = mapped_column(String(50), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class CommandLogDB(Base):
    """ORM model for the lights_command_log table."""

    __tablename__ = "lights_command_log"
    __table_args__ = {"schema": "light"}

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


class LightTelemetryDB(Base):
    """ORM model for the lights_telemetry history table."""

    __tablename__ = "lights_telemetry"
    __table_args__ = {"schema": "light"}

    id: Mapped[_uuid.UUID] = mapped_column(
        primary_key=True,
        default=_uuid.uuid4,
        server_default=func.gen_random_uuid(),
    )
    device_id: Mapped[str] = mapped_column(String(36), nullable=False)
    is_on: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    brightness: Mapped[int | None] = mapped_column(Integer, nullable=True)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
