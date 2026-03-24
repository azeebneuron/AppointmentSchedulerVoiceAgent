import uuid
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.models.appointment import AppointmentResponse, AppointmentStatus


@pytest.fixture
def mock_run_context():
    return MagicMock()


@pytest.fixture
def sample_appointment():
    return AppointmentResponse(
        id=uuid.uuid4(),
        customer_name="Raj Kumar",
        phone="+919876543210",
        appointment_type="loan_consultation",
        branch="main_branch",
        scheduled_at=datetime(2026, 4, 1, 10, 0, tzinfo=timezone.utc),
        google_event_id="gcal_123",
        status=AppointmentStatus.scheduled,
        language="hi-IN",
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )


@pytest.mark.asyncio
@patch("src.tools.availability.calendar_service")
async def test_check_availability_returns_slots(mock_cal, mock_run_context):
    from src.tools.availability import check_availability

    mock_cal.get_available_slots.return_value = [
        datetime(2026, 4, 1, 9, 0, tzinfo=timezone.utc),
        datetime(2026, 4, 1, 11, 0, tzinfo=timezone.utc),
        datetime(2026, 4, 1, 14, 0, tzinfo=timezone.utc),
    ]

    result = await check_availability(mock_run_context, date="2026-04-01", appointment_type="loan_consultation")
    assert "09:00" in result
    assert "11:00" in result
    assert "14:00" in result


@pytest.mark.asyncio
@patch("src.tools.availability.calendar_service")
async def test_check_availability_no_slots(mock_cal, mock_run_context):
    from src.tools.availability import check_availability

    mock_cal.get_available_slots.return_value = []

    result = await check_availability(mock_run_context, date="2026-04-01", appointment_type="loan_consultation")
    assert "No available slots" in result


@pytest.mark.asyncio
@patch("src.tools.booking.db_create_appointment")
@patch("src.tools.booking.calendar_service")
async def test_create_appointment_success(mock_cal, mock_db, mock_run_context, sample_appointment):
    from src.tools.booking import create_appointment

    mock_cal.create_event.return_value = "gcal_123"
    mock_db.return_value = sample_appointment

    result = await create_appointment(
        mock_run_context,
        customer_name="Raj Kumar",
        phone="+919876543210",
        date="2026-04-01",
        time="10:00",
        appointment_type="loan_consultation",
        branch="main_branch",
    )

    assert "booked successfully" in result
    mock_cal.create_event.assert_called_once()
    mock_db.assert_called_once()


@pytest.mark.asyncio
@patch("src.tools.lookup.get_appointments_by_phone")
async def test_lookup_appointment_found(mock_db, mock_run_context, sample_appointment):
    from src.tools.lookup import lookup_appointment

    mock_db.return_value = [sample_appointment]

    result = await lookup_appointment(mock_run_context, phone="+919876543210")
    assert "Loan Consultation" in result
    assert str(sample_appointment.id) in result


@pytest.mark.asyncio
@patch("src.tools.lookup.get_appointments_by_phone")
async def test_lookup_appointment_not_found(mock_db, mock_run_context):
    from src.tools.lookup import lookup_appointment

    mock_db.return_value = []

    result = await lookup_appointment(mock_run_context, phone="+919999999999")
    assert "No active appointments" in result


@pytest.mark.asyncio
@patch("src.tools.cancel.db_cancel")
@patch("src.tools.cancel.get_appointment_by_id")
@patch("src.tools.cancel.calendar_service")
async def test_cancel_appointment_success(mock_cal, mock_get, mock_cancel, mock_run_context, sample_appointment):
    from src.tools.cancel import cancel_appointment

    mock_get.return_value = sample_appointment
    cancelled = sample_appointment.model_copy(update={"status": AppointmentStatus.cancelled})
    mock_cancel.return_value = cancelled

    result = await cancel_appointment(mock_run_context, appointment_id=str(sample_appointment.id))
    assert "cancelled successfully" in result
    mock_cal.delete_event.assert_called_once_with("gcal_123")
