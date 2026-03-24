from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.services.calendar import CalendarService


@pytest.fixture
def calendar_service():
    with patch("src.services.calendar.build") as mock_build:
        mock_service = MagicMock()
        mock_build.return_value = mock_service
        svc = CalendarService(
            calendar_id="test-calendar",
            service_account_json="fake-path.json",
        )
        svc._service = mock_service
        yield svc, mock_service


def test_get_available_slots(calendar_service):
    svc, mock_service = calendar_service

    mock_events = mock_service.events.return_value
    mock_events.list.return_value.execute.return_value = {
        "items": [
            {
                "start": {"dateTime": "2026-04-01T10:00:00+00:00"},
                "end": {"dateTime": "2026-04-01T11:00:00+00:00"},
            },
        ]
    }

    slots = svc.get_available_slots(
        date=datetime(2026, 4, 1, tzinfo=timezone.utc),
        slot_duration_minutes=60,
    )

    # 10:00 is taken, so it should not be in available slots
    assert "10:00" not in [s.strftime("%H:%M") for s in slots]


def test_create_event(calendar_service):
    svc, mock_service = calendar_service

    mock_events = mock_service.events.return_value
    mock_events.insert.return_value.execute.return_value = {"id": "event_123"}

    event_id = svc.create_event(
        summary="Loan Consultation - Raj Kumar",
        start=datetime(2026, 4, 1, 14, 0, tzinfo=timezone.utc),
        end=datetime(2026, 4, 1, 15, 0, tzinfo=timezone.utc),
        description="Phone: +919876543210",
    )

    assert event_id == "event_123"
    mock_events.insert.assert_called_once()


def test_delete_event(calendar_service):
    svc, mock_service = calendar_service

    mock_events = mock_service.events.return_value
    mock_events.delete.return_value.execute.return_value = None

    svc.delete_event("event_123")

    mock_events.delete.assert_called_once()


def test_update_event(calendar_service):
    svc, mock_service = calendar_service

    mock_events = mock_service.events.return_value
    mock_events.patch.return_value.execute.return_value = {"id": "event_123"}

    svc.update_event(
        event_id="event_123",
        start=datetime(2026, 4, 2, 14, 0, tzinfo=timezone.utc),
        end=datetime(2026, 4, 2, 15, 0, tzinfo=timezone.utc),
    )

    mock_events.patch.assert_called_once()
