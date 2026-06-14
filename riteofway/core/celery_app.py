"""
RiteOfWay Celery Application Config.
"""
from celery import Celery
from celery.schedules import crontab
from riteofway.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "riteofway",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["riteofway.worker.tasks"]
)

# Configure Celery Beat to run the Escalation Engine every 6 hours
celery_app.conf.beat_schedule = {
    "check-escalations-every-6-hours": {
        "task": "riteofway.worker.tasks.check_and_trigger_escalations",
        "schedule": crontab(minute=0, hour="*/6"),
    },
}

celery_app.conf.timezone = "Asia/Kolkata"
