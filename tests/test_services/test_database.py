import uuid
from datetime import datetime, timezone

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.models.appointment import AppointmentCreate, AppointmentStatus, AppointmentUpdate, Base
from src.services import database as db_service


@pytest_asyncio.fixture(autouse=True)
async def setup_db(db_engine, monkeypatch):
    """Patch the database module to use the test in-memory engine."""
    test_session = async_sessionmaker(db_engine, class_=AsyncSession, expire_on_commit=False)
    monkeypatch.setattr(db_service, "async_session", test_session)


def _make_appointment_data(**overrides) -> AppointmentCreate:
    defaults = {
        "customer_name": "Raj Kumar",
        "phone": "+919876543210",
        "appointment_type": "loan_consultation",
        "branch": "main_branch",
        "scheduled_at": datetime(2026, 4, 1, 10, 0, tzinfo=timezone.utc),
        "language": "hi-IN",
    }
    defaults.update(overrides)
    return AppointmentCreate(**defaults)


@pytest.mark.asyncio
async def test_create_appointment():
    data = _make_appointment_data()
    result = await db_service.create_appointment(data, google_event_id="gcal_123")
    assert result.customer_name == "Raj Kumar"
    assert result.phone == "+919876543210"
    assert result.status == AppointmentStatus.scheduled
    assert result.google_event_id == "gcal_123"
    assert result.id is not None


@pytest.mark.asyncio
async def test_get_appointment_by_id():
    data = _make_appointment_data()
    created = await db_service.create_appointment(data)
    fetched = await db_service.get_appointment_by_id(created.id)
    assert fetched is not None
    assert fetched.id == created.id
    assert fetched.customer_name == "Raj Kumar"


@pytest.mark.asyncio
async def test_get_appointment_by_id_not_found():
    result = await db_service.get_appointment_by_id(uuid.uuid4())
    assert result is None


@pytest.mark.asyncio
async def test_get_appointments_by_phone():
    await db_service.create_appointment(_make_appointment_data(phone="+911111111111"))
    await db_service.create_appointment(_make_appointment_data(phone="+911111111111"))
    await db_service.create_appointment(_make_appointment_data(phone="+912222222222"))

    results = await db_service.get_appointments_by_phone("+911111111111")
    assert len(results) == 2
    assert all(r.phone == "+911111111111" for r in results)


@pytest.mark.asyncio
async def test_update_appointment_reschedule():
    data = _make_appointment_data()
    created = await db_service.create_appointment(data)
    new_time = datetime(2026, 4, 2, 14, 0, tzinfo=timezone.utc)
    updated = await db_service.update_appointment(created.id, AppointmentUpdate(scheduled_at=new_time))
    assert updated is not None
    assert updated.scheduled_at.replace(tzinfo=None) == new_time.replace(tzinfo=None)
    assert updated.status == AppointmentStatus.rescheduled


@pytest.mark.asyncio
async def test_cancel_appointment():
    data = _make_appointment_data()
    created = await db_service.create_appointment(data)
    cancelled = await db_service.cancel_appointment(created.id)
    assert cancelled is not None
    assert cancelled.status == AppointmentStatus.cancelled


@pytest.mark.asyncio
async def test_cancelled_appointments_excluded_from_phone_lookup():
    data = _make_appointment_data(phone="+913333333333")
    created = await db_service.create_appointment(data)
    await db_service.cancel_appointment(created.id)
    results = await db_service.get_appointments_by_phone("+913333333333")
    assert len(results) == 0
