import uuid
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.future import select

from src.config import settings
from src.models.appointment import (
    Appointment,
    AppointmentCreate,
    AppointmentResponse,
    AppointmentStatus,
    AppointmentUpdate,
    Base,
)

engine = create_async_engine(settings.database_url, echo=False)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def init_db() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def create_appointment(data: AppointmentCreate, google_event_id: str | None = None) -> AppointmentResponse:
    async with async_session() as session:
        appt = Appointment(
            customer_name=data.customer_name,
            phone=data.phone,
            appointment_type=data.appointment_type,
            branch=data.branch,
            scheduled_at=data.scheduled_at,
            google_event_id=google_event_id,
            status=AppointmentStatus.scheduled,
            language=data.language,
        )
        session.add(appt)
        await session.commit()
        await session.refresh(appt)
        return AppointmentResponse.model_validate(appt)


async def get_appointment_by_id(appointment_id: uuid.UUID) -> AppointmentResponse | None:
    async with async_session() as session:
        result = await session.execute(select(Appointment).where(Appointment.id == appointment_id))
        appt = result.scalar_one_or_none()
        if appt is None:
            return None
        return AppointmentResponse.model_validate(appt)


async def get_appointments_by_phone(phone: str) -> list[AppointmentResponse]:
    async with async_session() as session:
        result = await session.execute(
            select(Appointment)
            .where(Appointment.phone == phone, Appointment.status != AppointmentStatus.cancelled)
            .order_by(Appointment.scheduled_at.desc())
        )
        appointments = result.scalars().all()
        return [AppointmentResponse.model_validate(a) for a in appointments]


async def update_appointment(appointment_id: uuid.UUID, data: AppointmentUpdate) -> AppointmentResponse | None:
    async with async_session() as session:
        result = await session.execute(select(Appointment).where(Appointment.id == appointment_id))
        appt = result.scalar_one_or_none()
        if appt is None:
            return None
        if data.scheduled_at is not None:
            appt.scheduled_at = data.scheduled_at
            appt.status = AppointmentStatus.rescheduled
        if data.status is not None:
            appt.status = data.status
        await session.commit()
        await session.refresh(appt)
        return AppointmentResponse.model_validate(appt)


async def cancel_appointment(appointment_id: uuid.UUID) -> AppointmentResponse | None:
    return await update_appointment(appointment_id, AppointmentUpdate(status=AppointmentStatus.cancelled))
