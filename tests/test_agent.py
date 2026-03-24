import pytest
from unittest.mock import patch, AsyncMock

from livekit.agents import AgentSession, mock_tools
from livekit.plugins import google

from src.agent import AppointmentAgent


@pytest.mark.asyncio
async def test_agent_greets_and_asks_language():
    async with (
        google.LLM(model="gemini-2.0-flash") as llm,
        AgentSession(llm=llm) as session,
    ):
        await session.start(AppointmentAgent())

        result = await session.run(user_input="Hello")

        await result.expect.next_event().is_message(role="assistant").judge(
            llm, intent="Greets the customer and asks about language preference or how to help."
        )


@pytest.mark.asyncio
async def test_agent_asks_for_verification():
    async with (
        google.LLM(model="gemini-2.0-flash") as llm,
        AgentSession(llm=llm) as session,
    ):
        await session.start(AppointmentAgent())

        result = await session.run(user_input="Hi, I want to book an appointment")

        await result.expect.next_event().is_message(role="assistant").judge(
            llm, intent="Asks for customer name and phone number for verification."
        )


@pytest.mark.asyncio
async def test_agent_checks_availability_for_booking():
    async with (
        google.LLM(model="gemini-2.0-flash") as llm,
        AgentSession(llm=llm) as session,
    ):
        await session.start(AppointmentAgent())

        # Build conversation context
        await session.run(user_input="I want to book a loan consultation")
        await session.run(user_input="My name is Raj Kumar and my number is 9876543210")

        with mock_tools(
            AppointmentAgent,
            {"check_availability": lambda date, appointment_type: "Available slots on 2026-04-01: 09:00, 11:00, 14:00"},
        ):
            result = await session.run(user_input="I want to come on April 1st")

            result.expect.contains_function_call(name="check_availability")


@pytest.mark.asyncio
async def test_agent_looks_up_appointments_for_cancellation():
    async with (
        google.LLM(model="gemini-2.0-flash") as llm,
        AgentSession(llm=llm) as session,
    ):
        await session.start(AppointmentAgent())

        await session.run(user_input="I need to cancel my appointment")
        await session.run(user_input="My name is Raj and phone is 9876543210")

        with mock_tools(
            AppointmentAgent,
            {"lookup_appointment": lambda phone: "Active appointments:\nID: abc-123 | Type: Loan Consultation | Date: 2026-04-01 10:00 | Branch: main_branch | Status: scheduled"},
        ):
            result = await session.run(user_input="Please look up my appointment")

            result.expect.contains_function_call(name="lookup_appointment")
