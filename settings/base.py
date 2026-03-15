from __future__ import annotations
import os

from pathlib import Path



BASE_DIR = Path(__file__).resolve().parent.parent


LOG_DIR = os.getenv("LOG_DIR", "logs")





LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "console": {"class": "logging.StreamHandler"},
        "file": {
            "class": "logging.FileHandler",
            "filename": f"{LOG_DIR}/app.log",
        },
    },
    "root": {
        "handlers": ["console", "file"],
        "level": os.getenv("LOG_LEVEL", "INFO"),
    },
}



# SECURITY
SECRET_KEY = "dev"
DEBUG = False
ALLOWED_HOSTS: list[str] = []

# APPS
INSTALLED_APPS = [
    # third-party
    "rest_framework",
    "rest_framework_simplejwt",

    # local apps (лежит в apps/)
    "apps.users",
    "apps.blog",
    "apps.core"
    "apps.core.apps.CoreConfig",

    # django
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
     "django_extensions",
    "django.contrib.staticfiles",
    "drf_spectacular",

]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "apps.core.middleware.UserLocaleMiddleware"
]

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": "redis://127.0.0.1:6379/1",
    }
}

ROOT_URLCONF = "settings.urls"
WSGI_APPLICATION = "settings.wsgi.application"
ASGI_APPLICATION = "settings.asgi.application"

# DB set in settings/env/local.py or settings/env/prod.py
DATABASES = {}

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ]
        },
    }
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

LANGUAGES = [
    ("en-US", "English"),
    ("ru", "Russian"),
    ("kk","Kazakh"),
]

LOCALE_PATHS = (
    BASE_DIR / "locale",
)

STATIC_URL = "static/"
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Custom user model (ВАЖНО до первых миграций)
AUTH_USER_MODEL = "users.User"

# DRF + JWT
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
}

EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
DEFAULT_FROM_EMAIL = "blog_api.local"


SPECTACULAR_SETTINGS = {
    "TITLE": "Blog API",
    "DESCRIPTION": "Blog API",
    "VERSION": "2.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "TAGS": [
        {"name":"Auth"},
        {"name":"Posts"},
        {"name":"Comments"},
        {"name":"Stats"},
    ],

}