import os

env = os.getenv("DJANGO_ENV", "local")

if env == "prod":
    from .env.prod import *  # noqa
else:
    from .env.local import *  # noqa
