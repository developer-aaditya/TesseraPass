import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")

# Create a new Celery instance with the name "tesserapass"
app = Celery("tesserapass")

# Read configuration from Django settings, the CELERY namespace would make celery
# config keys have `CELERY_` prefix.
app.config_from_object("django.conf:settings", namespace="CELERY")

# Load task modules from all registered Django app configs.
app.autodiscover_tasks()
