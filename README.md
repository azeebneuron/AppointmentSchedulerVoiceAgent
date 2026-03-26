# Voice AI Banking Appointment Setter

A voice-powered appointment management system for banking, built on LiveKit Cloud with Sarvam STT/TTS.

## Features

- Book, reschedule, and cancel banking appointments via voice
- Supports all Sarvam-supported Indian languages + English
- Google Calendar integration for availability
- PostgreSQL storage for appointment records
- Pluggable LLM (Gemini or Groq)
- Web and phone (SIP) connectivity

## Setup

1. Copy environment template and fill in your credentials:

```bash
cp .env.local.example .env.local
```

2. Install dependencies:

```bash
uv sync
```

3. Set up the database:

```bash
uv run alembic upgrade head
```

4. Download model files (VAD, turn detector, noise cancellation):

```bash
uv run src/agent.py download-files
```

5. Run the agent:

```bash
uv run src/agent.py dev
```

## Configuration

Set `LLM_PROVIDER` in `.env.local` to switch between Gemini and Groq:

- `LLM_PROVIDER=gemini` (default)
- `LLM_PROVIDER=groq`

## Testing

```bash
uv run pytest tests/ -v
```

## Project Structure

- `src/agent.py` — Main voice agent
- `src/config.py` — Configuration
- `src/prompts.py` — System prompt
- `src/tools/` — Agent tools (booking, availability, lookup, reschedule, cancel)
- `src/services/` — Google Calendar and database services
- `src/models/` — Data models
- `src/llm/` — Pluggable LLM provider
- `frontend/` — Web client
- `tests/` — Test suite
