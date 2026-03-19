from app.db.session import SessionLocal
from app.services.ingestion import ingest_events
from app.workers.celery_app import celery_app


@celery_app.task(name="app.workers.tasks.ingest_updates", autoretry_for=(Exception,), retry_backoff=True, max_retries=3)
def ingest_updates() -> int:
    db = SessionLocal()
    try:
        return ingest_events(db)
    finally:
        db.close()
