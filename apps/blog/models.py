from django.db import models
from django.utils.translation import gettext_lazy as _


class Category(models.Model):
    slug = models.SlugField(unique=True, verbose_name=_("slug"))

    name_en = models.CharField(
        max_length=255,
        verbose_name=_("name in English")
    )

    name_ru = models.CharField(
        max_length=255,
        verbose_name=_("name in Russian")
    )

    name_kk = models.CharField(
        max_length=255,
        verbose_name=_("name in Kazakh")
    )

    class Meta:
        verbose_name = _("category")
        verbose_name_plural = _("categories")

    def __str__(self):
        return self.name_en