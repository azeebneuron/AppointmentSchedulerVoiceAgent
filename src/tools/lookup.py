from livekit.agents import RunContext
from livekit.agents.llm import function_tool

from src.services.database import get_appointments_by_phone


@function_tool()
async def lookup_appointment(
    context: RunContext,
    phone: str,
) -> str:
    """Look up existing appointments for a customer by phone number.

    Args:
        phone: Customer phone number to search for.
    """
    appointments = await get_appointments_by_phone(phone)

    if not appointments:
        return "No active appointments found for this phone number."

    lines = []
    for appt in appointments:
        lines.append(
            f"ID: {appt.id} | "
            f"Type: {appt.appointment_type.replace('_', ' ').title()} | "
            f"Date: {appt.scheduled_at.strftime('%Y-%m-%d %H:%M')} | "
            f"Branch: {appt.branch} | "
            f"Status: {appt.status.value}"
        )

    return "Active appointments:\n" + "\n".join(lines)
