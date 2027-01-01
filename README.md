# ticket-triage-api

REST API built with FastAPI and Pydantic for structured extraction and classification of support tickets, persisted in PostgreSQL with a deterministic stub classifier for offline testing and an optional Gemini adapter.

## Architecture

- `app/classifier/base.py`: `LLMClassifier` interface returning validated `TriageExtraction` payloads.
- `app/classifier/stub.py`: Deterministic rule-based `StubLLMClassifier` (default, zero API keys).
- `app/classifier/gemini_client.py`: Gemini adapter with timeout handling.
- `app/database.py` & `app/models.py`: SQLAlchemy engine, session dependency, and `Ticket` model.
- `app/router.py`: `POST /tickets/triage` and `GET /tickets` (with `category` and `severity` filters).
- `app/main.py`: FastAPI app, startup table creation, and `GET /health`.

## Quickstart (Docker Compose)

1. Copy `.env.example` to `.env` and adjust values if using Gemini (`CLASSIFIER_PROVIDER=gemini` + API key).
2. Start PostgreSQL and the API:

```bash
docker compose up --build -d