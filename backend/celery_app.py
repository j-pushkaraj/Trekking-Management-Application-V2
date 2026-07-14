from celery import Celery
from celery.schedules import crontab

celery_app = Celery(
    "trekking",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/0",
    include=["tasks"]
)

# Optional configuration
celery_app.conf.update(
    timezone='Asia/Kolkata',
    enable_utc=True,
)

# Celery Beat scheduler configuration for automated batch jobs
celery_app.conf.beat_schedule = {
    # 1. Daily Reminders - Runs daily at 7:30 PM (19:30) Asia/Kolkata timezone
    'send-daily-reminders-daily': {
        'task': 'tasks.send_daily_reminders_task',
        'schedule': crontab(hour=19, minute=30),
    },
    # 2. Monthly Activity Report - Runs on the first day of every month at midnight
    'generate-monthly-report-monthly': {
        'task': 'tasks.generate_monthly_report_task',
        'schedule': crontab(day_of_month=1, hour=0, minute=0),
    },
}
