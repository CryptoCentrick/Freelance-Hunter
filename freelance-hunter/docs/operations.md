# Operations

## Health

- `GET /health`
- `GET /metrics`

## Deployment

```bash
cp .env.example .env
docker compose up --build -d
```

## Database

```bash
alembic upgrade head
python scripts/create_admin.py
```

## Scraping

Scraping runs conservatively every 15 minutes in the scheduler. Agents use randomized delays and bounded retry backoff. If a platform blocks or changes layout, the error is logged and the workflow continues.

