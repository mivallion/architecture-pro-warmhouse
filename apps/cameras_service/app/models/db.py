"""SQLAlchemy 2.0 ORM models for the cameras schema."""

import uuid as _uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Base for all ORM models."""

    pass


class CameraDB(Base):
    """ORM model for the cameras table."""

    __tablename__ = "cameras"
    __table_args__ = {"schema": "cameras"}

    device_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    user_id: Mapped[str] = mapped_column(String(36), nullable=False)
    house_id: Mapped[str] = mapped_column(String(36), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    is_recording: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    stream_url: Mapped[str | None] = mapped_column(String, nullable=True)
    last_command: Mapped[str | None] = mapped_column(String(50), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class CameraCommandLogDB(Base):
    """ORM model for the cameras_command_log table."""

    __tablename__ = "cameras_command_log"
    __table_args__ = {"schema": "cameras"}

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


class CameraTelemetryDB(Base):
    """ORM model for the cameras_telemetry history table."""

    __tablename__ = "cameras_telemetry"
    __table_args__ = {"schema": "cameras"}

    id: Mapped[_uuid.UUID] = mapped_column(
        primary_key=True,
        default=_uuid.uuid4,
        server_default=func.gen_random_uuid(),
    )
    device_id: Mapped[str] = mapped_column(String(36), nullable=False)
    is_recording: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    stream_url: Mapped[str | None] = mapped_column(String, nullable=True)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
