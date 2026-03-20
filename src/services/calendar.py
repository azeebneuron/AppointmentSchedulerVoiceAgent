from datetime import datetime, time, timedelta, timezone

from google.oauth2 import service_account
from googleapiclient.discovery import build

from src.config import settings

SCOPES = ["https://www.googleapis.com/auth/calendar"]

# Business hours: 9 AM to 5 PM
BUSINESS_START = time(9, 0)
BUSINESS_END = time(17, 0)


class CalendarService:
    def __init__(
        self,
        calendar_id: str | None = None,
        service_account_json: str | None = None,
    ):
        self._calendar_id = calendar_id or settings.google_calendar_id
        self._service = None
        self._sa_json = service_account_json or settings.google_service_account_json

    def _get_service(self):
        if self._service is None:
            credentials = service_account.Credentials.from_service_account_file(
                self._sa_json, scopes=SCOPES
            )
            self._service = build("calendar", "v3", credentials=credentials)
        return self._service

    def get_available_slots(
        self,
        date: datetime,
        slot_duration_minutes: int = 60,
    ) -> list[datetime]:
        service = self._get_service()

        day_start = datetime.combine(date.date(), BUSINESS_START, tzinfo=date.tzinfo or timezone.utc)
        day_end = datetime.combine(date.date(), BUSINESS_END, tzinfo=date.tzinfo or timezone.utc)

        events_result = (
            service.events()
            .list(
                calendarId=self._calendar_id,
                timeMin=day_start.isoformat(),
                timeMax=day_end.isoformat(),
                singleEvents=True,
                orderBy="startTime",
            )
            .execute()
        )

        busy_times = []
        for event in events_result.get("items", []):
            start = datetime.fromisoformat(event["start"]["dateTime"])
            end = datetime.fromisoformat(event["end"]["dateTime"])
            busy_times.append((start, end))

        available = []
        current = day_start
        slot_delta = timedelta(minutes=slot_duration_minutes)

        while current + slot_delta <= day_end:
            slot_end = current + slot_delta
            is_free = all(
                slot_end <= busy_start or current >= busy_end
                for busy_start, busy_end in busy_times
            )
            if is_free:
                available.append(current)
            current += slot_delta

        return available

    def create_event(
        self,
        summary: str,
        start: datetime,
        end: datetime,
        description: str = "",
    ) -> str:
        service = self._get_service()
        event = {
            "summary": summary,
            "description": description,
            "start": {"dateTime": start.isoformat(), "timeZone": "UTC"},
            "end": {"dateTime": end.isoformat(), "timeZone": "UTC"},
        }
        result = service.events().insert(calendarId=self._calendar_id, body=event).execute()
        return result["id"]

    def delete_event(self, event_id: str) -> None:
        service = self._get_service()
        service.events().delete(calendarId=self._calendar_id, eventId=event_id).execute()

    def update_event(
        self,
        event_id: str,
        start: datetime | None = None,
        end: datetime | None = None,
        summary: str | None = None,
    ) -> None:
        service = self._get_service()
        body: dict = {}
        if start:
            body["start"] = {"dateTime": start.isoformat(), "timeZone": "UTC"}
        if end:
            body["end"] = {"dateTime": end.isoformat(), "timeZone": "UTC"}
        if summary:
            body["summary"] = summary
        service.events().patch(calendarId=self._calendar_id, eventId=event_id, body=body).execute()


# Module-level singleton
calendar_service = CalendarService()
