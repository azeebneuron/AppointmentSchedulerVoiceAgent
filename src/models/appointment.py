import uuid
from datetime import datetime
from enum import Enum

from pydantic import BaseModel
from sqlalchemy import Column, DateTime, String, func
from sqlalchemy.dialects.postgresql import UUID, ENUM
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


class AppointmentStatus(str, Enum):
    scheduled = "scheduled"
    rescheduled = "rescheduled"
    cancelled = "cancelled"


class Appointment(Base):
    __tablename__ = "appointments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    customer_name = Column(String, nullable=False)
    phone = Column(String, nullable=False)
    appointment_type = Column(String, nullable=False)
    branch = Column(String, nullable=False)
    scheduled_at = Column(DateTime(timezone=True), nullable=False)
    google_event_id = Column(String, nullable=True)
    status = Column(
        ENUM(AppointmentStatus, name="appointment_status", create_type=True),
        nullable=False,
        default=AppointmentStatus.scheduled,
    )
    language = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


# Pydantic schemas for validation
class AppointmentCreate(BaseModel):
    customer_name: str
    phone: str
    appointment_type: str
    branch: str
    scheduled_at: datetime
    language: str | None = None


class AppointmentUpdate(BaseModel):
    scheduled_at: datetime | None = None
    status: AppointmentStatus | None = None


class AppointmentResponse(BaseModel):
    id: uuid.UUID
    customer_name: str
    phone: str
    appointment_type: str
    branch: str
    scheduled_at: datetime
    google_event_id: str | None
    status: AppointmentStatus
    language: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
