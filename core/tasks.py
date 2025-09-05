from apscheduler.schedulers.background import BackgroundScheduler
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
from .models import Message
from .auth_utils import send_verification_email_sync

_scheduler = None
_email_queue = []  # very simple in-memory queue for demo


def enqueue_email(email, verify_url):
    _email_queue.append((email, verify_url))


def job_send_emails():
    # send any queued emails
    while _email_queue:
        email, url = _email_queue.pop(0)
        send_verification_email_sync(email, url)


def job_housekeeping():
    cutoff = timezone.now() - timedelta(days=getattr(settings, 'HISTORY_MAX_DAYS', 30))
    qs = Message.objects.filter(created_at__lt=cutoff)
    count = qs.count()
    qs.delete()
    # In real life, also prune orphaned sessions.


def start_scheduler():
    global _scheduler
    if _scheduler:
        return _scheduler
    _scheduler = BackgroundScheduler(timezone=str(timezone.get_current_timezone()))
    _scheduler.add_job(job_send_emails, 'interval', seconds=20, id='email_sender', replace_existing=True)
    _scheduler.add_job(job_housekeeping, 'interval', hours=12, id='housekeeping', replace_existing=True)
    _scheduler.start()
    return _scheduler

