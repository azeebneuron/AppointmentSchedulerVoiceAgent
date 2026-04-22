from livekit.agents.llm import LLM
from livekit.plugins import google, groq

from src.config import settings


def create_llm() -> LLM:
    provider = settings.llm_provider.lower()

    if provider == "gemini":
        return google.LLM(
            model="gemini-2.5-flash",
            api_key=settings.google_api_key,
        )
    elif provider == "groq":
        return groq.LLM(
            model="llama-3.3-70b-versatile",
        )
    else:
        raise ValueError(f"Unsupported LLM provider: {provider}. Use 'gemini' or 'groq'.")
