# AstroHub MVP

AstroHub centralizes observatory/space-object updates, adds social feed features, and gamifies participation.

## Stack
- Python 3.12, FastAPI, SQLAlchemy, Alembic
- PostgreSQL 16, Redis, Celery worker + beat
- Poetry, Pytest, Ruff, Black

## Run locally (Docker)
```bash
docker-compose up --build
```
API docs: http://localhost:8000/docs

## Migrations
```bash
alembic upgrade head
alembic downgrade -1
```

## Run API / Workers without docker
```bash
poetry install
poetry run alembic upgrade head
poetry run uvicorn app.main:app --reload
poetry run celery -A app.workers.celery_app.celery_app worker -l info
poetry run celery -A app.workers.celery_app.celery_app beat -l info
```

## Seed demo data
```bash
poetry run python scripts/seed_demo.py
```

## Sample cURL
```bash
curl http://localhost:8000/health
curl -X POST 'http://localhost:8000/dev/login?handle=nova'
curl http://localhost:8000/feed
```

## Notes
- Connectors are adapter-based with mock connectors for MVP/local dev.
- Ingestion task runs every 15 minutes via Celery beat.
- Structured JSON logs include request correlation IDs.
