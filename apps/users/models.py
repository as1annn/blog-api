from __future__ import annotations

from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.core.exceptions import ValidationError
from django.db import models


class UserManager(BaseUserManager):
    def create_user(self, email: str, password: str | None = None, **extra):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email: str, password: str | None = None, **extra):
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        extra.setdefault("is_active", True)
        return self.create_user(email, password, **extra)

from zoneinfo import available_timezones
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
def validate_timezone(value):
    if value not in available_timezones():
        raise ValidationError()


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100, blank=True)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS: list[str] = []

    def __str__(self) -> str:
        return self.email

    prefered_languages = models.CharField(
        max_length=100,
        choices=[
            ("en", "English"),
            ("ru", "Russian"),
            ("kk","Kazakh")
        ],
        default="en",
        verbose_name="Language",
    )
    timezone = models.CharField(
        max_length=100,
        default="UTC",
        verbose_name=("Timezone"),
    )
