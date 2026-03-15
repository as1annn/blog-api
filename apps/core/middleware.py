from django.conf import settings
from django.utils import timezone, translation

SUPPORTED_LANGUAGES = {code for code, _ in settings.LANGUAGES}


class UserLocaleMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        language = self.get_language(request)
        translation.activate(language)
        request.LANGUAGE_CODE = language

        if getattr(request, "user", None) and request.user.is_authenticated:
            tz = getattr(request.user, "timezone", "UTC")
            timezone.activate(tz)
        else:
            timezone.deactivate()

        response = self.get_response(request)

        translation.deactivate()
        timezone.deactivate()
        return response

    def get_language(self, request):
        user = getattr(request, "user", None)
        if user and user.is_authenticated and getattr(user, "preferred_language", None) in SUPPORTED_LANGUAGES:
            return user.preferred_language

        lang_param = request.GET.get("lang")
        if lang_param in SUPPORTED_LANGUAGES:
            return lang_param

        accept_language = request.META.get("HTTP_ACCEPT_LANGUAGE", "")
        parts = [p.strip() for p in accept_language.split(",") if p.strip()]
        for part in parts:
            lang = part.split(";")[0].strip().lower()
            short = lang.split("-")[0]
            if short in SUPPORTED_LANGUAGES:
                return short

        return settings.LANGUAGE_CODE