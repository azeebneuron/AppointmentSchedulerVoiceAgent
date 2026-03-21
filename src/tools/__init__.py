from src.tools.availability import check_availability
from src.tools.booking import create_appointment
from src.tools.cancel import cancel_appointment
from src.tools.lookup import lookup_appointment
from src.tools.reschedule import reschedule_appointment

ALL_TOOLS = [
    check_availability,
    create_appointment,
    lookup_appointment,
    reschedule_appointment,
    cancel_appointment,
]
