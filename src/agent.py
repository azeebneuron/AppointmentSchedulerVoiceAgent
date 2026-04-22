from dotenv import load_dotenv

from livekit import agents, rtc
from livekit.agents import Agent, AgentServer, AgentSession, JobContext, room_io
from livekit.plugins import noise_cancellation, sarvam, silero
from livekit.plugins.turn_detector.multilingual import MultilingualModel

from src.config import settings
from src.llm.provider import create_llm
from src.prompts import SYSTEM_PROMPT
from src.tools import ALL_TOOLS

load_dotenv(".env.local")


class AppointmentAgent(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions=SYSTEM_PROMPT,
            tools=ALL_TOOLS,
        )

    async def on_enter(self) -> None:
        await self.session.generate_reply(
            instructions=(
                "Generate one short opening message entirely in Hindi, using natural Devanagari. You are a female agent"
                f"Warmly welcome the customer to {settings.default_branch}, ask which language they "
                "would like to continue in, and ask how you can help them today. "
            )
        )


server = AgentServer()


@server.rtc_session(agent_name="appointment-setter")
async def entrypoint(ctx: JobContext):
    stt = sarvam.STT(
        language=settings.default_language,
        api_key=settings.sarvam_api_key,
    )

    tts = sarvam.TTS(
        target_language_code=settings.default_language,
        api_key=settings.sarvam_api_key,
    )

    llm = create_llm()

    session = AgentSession(
        stt=stt,
        llm=llm,
        tts=tts,
        vad=silero.VAD.load(),
        turn_handling=agents.TurnHandlingOptions(
            turn_detection=MultilingualModel(),
        ),
    )

    await session.start(
        room=ctx.room,
        agent=AppointmentAgent(),
        room_options=room_io.RoomOptions(
            audio_input=room_io.AudioInputOptions(
                noise_cancellation=noise_cancellation.BVC(),
            ),
        ),
    )


if __name__ == "__main__":
    agents.cli.run_app(server)
