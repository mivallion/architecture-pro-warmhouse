"""SQLAlchemy 2.0 ORM models for the custom_devices schema."""

import uuid as _uuid
from datetime import datetime

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Base for all ORM models."""

    pass


class CustomDeviceDB(Base):
    """ORM model for the custom_devices table."""

    __tablename__ = "custom_devices"
    __table_args__ = {"schema": "custom_devices"}

    device_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    user_id: Mapped[str] = mapped_column(String(36), nullable=False)
    house_id: Mapped[str] = mapped_column(String(36), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    protocol: Mapped[str] = mapped_column(nullable=False)
    state: Mapped[str] = mapped_column(nullable=False, default="off")
    last_command: Mapped[str | None] = mapped_column(String(50), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class CommandLogDB(Base):
    """ORM model for the custom_devices_command_log table."""

    __tablename__ = "custom_devices_command_log"
    __table_args__ = {"schema": "custom_devices"}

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


class CustomDeviceTelemetryDB(Base):
    """ORM model for the custom_devices_telemetry history table."""

    __tablename__ = "custom_devices_telemetry"
    __table_args__ = {"schema": "custom_devices"}

    id: Mapped[_uuid.UUID] = mapped_column(
        primary_key=True,
        default=_uuid.uuid4,
        server_default=func.gen_random_uuid(),
    )
    device_id: Mapped[str] = mapped_column(String(36), nullable=False)
    state: Mapped[str | None] = mapped_column(String, nullable=True)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
