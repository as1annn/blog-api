from __future__ import annotations

import logging

from django_ratelimit.decorators import ratelimit
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView

from apps.blog.constants import RATE_LIMIT_EXCEEDED_DETAIL

logger = logging.getLogger("users")


class RateLimitedTokenObtainPairView(TokenObtainPairView):
    @ratelimit(key="ip", rate="10/m", method="POST", block=False)
    def post(self, request: Request, *args, **kwargs) -> Response:
        logger.info("Login attempt for email: %s", request.data.get("email"))

        if getattr(request, "limited", False):
            logger.warning("Login rate limit exceeded for ip")
            return Response(RATE_LIMIT_EXCEEDED_DETAIL, status=status.HTTP_429_TOO_MANY_REQUESTS)

        response = super().post(request, *args, **kwargs)
        if response.status_code == 200:
            logger.info("Login success for email: %s", request.data.get("email"))
        else:
            logger.warning("Login failed for email=%s status=%s", request.data.get("email"), response.status_code)
        return response
