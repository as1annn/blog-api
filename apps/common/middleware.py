from __future__ import annotations

import logging
from django.conf import settings

logger = logging.getLogger("requests")


class DebugRequestLogMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if settings.DEBUG:
            logger.info("REQ %s %s", request.method, request.path)
        return self.get_response(request)
