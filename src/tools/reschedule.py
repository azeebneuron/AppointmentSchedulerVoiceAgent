import uuid
from datetime import datetime, timedelta, timezone

from livekit.agents import RunContext
from livekit.agents.llm import function_tool

from src.models.appointment import AppointmentUpdate
from src.services.calendar import calendar_service
from src.services.database import get_appointment_by_id, update_appointment


@function_tool()
async def reschedule_appointment(
    context: RunContext,
    appointment_id: str,
    new_date: str,
    new_time: str,
) -> str:
    """Reschedule an existing appointment to a new date and time.

    Args:
        appointment_id: The UUID of the appointment to reschedule.
        new_date: New date in YYYY-MM-DD format.
        new_time: New time in HH:MM format (24-hour).
    """
    try:
        appt_uuid = uuid.UUID(appointment_id)
    except ValueError:
        return "Invalid appointment ID format."

    appt = await get_appointment_by_id(appt_uuid)
    if appt is None:
        return "Appointment not found."

    try:
        new_scheduled_at = datetime.strptime(f"{new_date} {new_time}", "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
    except ValueError:
        return "Invalid date or time format. Use YYYY-MM-DD and HH:MM."

    # Update Google Calendar event
    if appt.google_event_id:
        try:
            new_end = new_scheduled_at + timedelta(hours=1)
            calendar_service.update_event(
                event_id=appt.google_event_id,
                start=new_scheduled_at,
                end=new_end,
            )
        except Exception:
            pass

    updated = await update_appointment(appt_uuid, AppointmentUpdate(scheduled_at=new_scheduled_at))
    if updated is None:
        return "Failed to reschedule appointment."

    return (
        f"Appointment rescheduled successfully. "
        f"New date: {new_date} at {new_time}."
    )
