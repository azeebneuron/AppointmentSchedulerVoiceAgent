from datetime import datetime, timedelta, timezone

from livekit.agents import RunContext
from livekit.agents.llm import function_tool

from src.models.appointment import AppointmentCreate
from src.services.calendar import calendar_service
from src.services.database import create_appointment as db_create_appointment


@function_tool()
async def create_appointment(
    context: RunContext,
    customer_name: str,
    phone: str,
    date: str,
    time: str,
    appointment_type: str,
    branch: str,
) -> str:
    """Book a new appointment for the customer.

    Args:
        customer_name: Full name of the customer.
        phone: Customer phone number.
        date: Appointment date in YYYY-MM-DD format.
        time: Appointment time in HH:MM format (24-hour).
        appointment_type: Type of appointment (e.g. loan_consultation).
        branch: Bank branch name.
    """
    try:
        scheduled_at = datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
    except ValueError:
        return "Invalid date or time format. Use YYYY-MM-DD for date and HH:MM for time."

    # Create Google Calendar event
    end_time = scheduled_at + timedelta(hours=1)
    summary = f"{appointment_type.replace('_', ' ').title()} - {customer_name}"
    description = f"Phone: {phone}\nType: {appointment_type}\nBranch: {branch}"

    try:
        event_id = calendar_service.create_event(
            summary=summary,
            start=scheduled_at,
            end=end_time,
            description=description,
        )
    except Exception:
        event_id = None

    # Save to database
    data = AppointmentCreate(
        customer_name=customer_name,
        phone=phone,
        appointment_type=appointment_type,
        branch=branch,
        scheduled_at=scheduled_at,
        language=None,
    )
    appt = await db_create_appointment(data, google_event_id=event_id)

    return (
        f"Appointment booked successfully. "
        f"ID: {appt.id}. "
        f"{appointment_type.replace('_', ' ').title()} on {date} at {time} "
        f"at {branch} branch."
    )
