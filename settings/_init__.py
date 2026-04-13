import os
from .celery import app as celery_app

__all__ = ["celery_app"]
env = os.getenv("DJANGO_ENV", "local")

if env == "prod":
    from .env.prod import *  # noqa
else:
    from .env.local import *  # noqa
