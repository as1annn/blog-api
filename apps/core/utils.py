from django.utils import timezone
from django.utils.formats import date_format


def format_localized_datetime(value):
    if not value:
        return None
    local_value = timezone.localtime(value)
    return date_format(local_value, format="DATETIME_FORMAT", use_l10n=True)