from datetime import datetime, timezone

from livekit.agents import RunContext
from livekit.agents.llm import function_tool

from src.services.calendar import calendar_service


@function_tool()
async def check_availability(
    context: RunContext,
    date: str,
    appointment_type: str,
) -> str:
    """Check available appointment slots for a given date.

    Args:
        date: The date to check in YYYY-MM-DD format.
        appointment_type: Type of appointment (e.g. loan_consultation, account_opening).
    """
    try:
        target_date = datetime.strptime(date, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError:
        return "Invalid date format. Please provide the date in YYYY-MM-DD format."

    slots = calendar_service.get_available_slots(date=target_date, slot_duration_minutes=60)

    if not slots:
        return f"No available slots on {date}. Please try another date."

    formatted = [s.strftime("%H:%M") for s in slots]
    return f"Available slots on {date}: {', '.join(formatted)}"
