from celery import Celery
from celery.schedules import crontab
from app.core.config import get_settings

settings = get_settings()
celery_app = Celery("astrohub", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.beat_schedule = {
    "ingest-every-15-min": {
        "task": "app.workers.tasks.ingest_updates",
        "schedule": crontab(minute="*/15"),
    }
}
celery_app.conf.timezone = "UTC"
