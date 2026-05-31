# Freelance Hunter

Freelance Hunter is a backend-first SaaS platform for monitoring freelance opportunities across Upwork, Fiverr, and LinkedIn Jobs. Telegram and the web dashboard are client layers; the core system is an API, scheduler, persistence layer, scoring engine, filtering engine, and AI analysis pipeline.

## Features

- FastAPI REST API with OpenAPI/Swagger.
- PostgreSQL persistence through SQLAlchemy async ORM.
- Redis caching for AI analysis, rate limiting, idempotency, and deduplication hints.
- APScheduler jobs for conservative platform discovery.
- Plugin-style scraper agents with randomized delays, bounded retries, backoff, and session persistence.
- Local keyword, budget, duplicate, and scam filtering before any OpenAI call.
- Token-efficient AI analysis with content hashes, compact prompts, JSON output, and persistent cache.
- Telegram alert delivery with inline save/ignore actions.
- JWT authentication, RBAC, password hashing, audit logging, request throttling, input validation, and secret-only configuration.
- Docker Compose for backend, scheduler, Telegram bot, Postgres, and Redis.

## Quick Start

```bash
cp .env.example .env
docker compose up --build
```

API docs will be available at `http://localhost:8000/docs`.

## Local Development

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
playwright install chromium
alembic upgrade head
uvicorn app.main:app --reload
```

## Commands

```bash
# database migrations
alembic revision --autogenerate -m "describe change"
alembic upgrade head

# development API
uvicorn app.main:app --reload

# scheduler
python -m app.scheduler.runner

# telegram bot
python -m app.notifications.bot

# tests and lint
pytest
ruff check .

# production docker deployment
docker compose up --build -d
```

## Architecture

The backend owns opportunity discovery, deduplication, analysis, scoring, alerting, settings, and historical data. Telegram, web dashboard, mobile, Discord, WhatsApp, or browser extension clients can all use the same API and data model.

Scraping is intentionally conservative. Agents use bounded retries, randomized waits, rate limits, sanitization, duplicate detection, and graceful layout-change handling. Official APIs can replace any agent by implementing the same `PlatformAgent` interface.

## Token Efficiency

OpenAI calls are treated as the most expensive system operation. Jobs pass local duplicate detection, keyword matching, budget checks, scam heuristics, and score pre-checks before they can reach AI analysis. Each AI result is cached by a deterministic content hash in Redis and in PostgreSQL.

## Security Notes

No secrets are committed. Set all secrets in `.env` or your deployment secret manager. Use strong values for `JWT_SECRET_KEY`, database credentials, OpenAI credentials, and Telegram credentials before production use.