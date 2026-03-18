from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # LiveKit
    livekit_url: str = ""
    livekit_api_key: str = ""
    livekit_api_secret: str = ""

    # Sarvam
    sarvam_api_key: str = ""

    # LLM
    llm_provider: str = "gemini"  # "gemini" or "groq"
    google_api_key: str = ""
    groq_api_key: str = ""

    # Google Calendar
    google_calendar_id: str = "primary"
    google_service_account_json: str = ""

    # Database
    database_url: str = "postgresql+asyncpg://user:pass@localhost:5432/appointments"

    # Agent
    default_language: str = "hi-IN"
    default_branch: str = "main_branch"
    appointment_types: list[str] = [
        "account_opening",
        "loan_consultation",
        "investment_advisory",
        "document_verification",
        "general_visit",
    ]

    model_config = {"env_file": ".env.local", "env_file_encoding": "utf-8"}


settings = Settings()
