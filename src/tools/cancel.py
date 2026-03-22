import uuid

from livekit.agents import RunContext
from livekit.agents.llm import function_tool

from src.services.calendar import calendar_service
from src.services.database import cancel_appointment as db_cancel, get_appointment_by_id


@function_tool()
async def cancel_appointment(
    context: RunContext,
    appointment_id: str,
) -> str:
    """Cancel an existing appointment.

    Args:
        appointment_id: The UUID of the appointment to cancel.
    """
    try:
        appt_uuid = uuid.UUID(appointment_id)
    except ValueError:
        return "Invalid appointment ID format."

    appt = await get_appointment_by_id(appt_uuid)
    if appt is None:
        return "Appointment not found."

    # Delete Google Calendar event
    if appt.google_event_id:
        try:
            calendar_service.delete_event(appt.google_event_id)
        except Exception:
            pass

    cancelled = await db_cancel(appt_uuid)
    if cancelled is None:
        return "Failed to cancel appointment."

    return (
        f"Appointment cancelled successfully. "
        f"The {appt.appointment_type.replace('_', ' ')} appointment "
        f"on {appt.scheduled_at.strftime('%Y-%m-%d at %H:%M')} has been cancelled."
    )
