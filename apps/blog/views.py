from __future__ import annotations

import logging
from django.core.cache import cache
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from .models import Post
from .serializers import PostSerializer
from .permissions import IsOwnerOrReadOnly
from drf_spectacular.utils import extend_schema, OpenApiExample, OpenApiResponse
logger = logging.getLogger(__name__)

POSTS_LIST_CACHE_KEY = "posts:list:v1"
POSTS_LIST_TTL_SECONDS = 60

from .throttles import PostCreateThrottle

class PostViewSet(viewsets.ModelViewSet):
    throttle_classes = [PostCreateThrottle]
    ...


class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.select_related("author").all().order_by("-created_at")
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]

    def list(self, request, *args, **kwargs):
        cached = cache.get(POSTS_LIST_CACHE_KEY)
        if cached is not None:
            logger.info("posts.list cache hit")
            return Response(cached)

        resp = super().list(request, *args, **kwargs)
        cache.set(POSTS_LIST_CACHE_KEY, resp.data, POSTS_LIST_TTL_SECONDS)
        logger.info("posts.list cache set")
        return resp

    def perform_create(self, serializer):
        post = serializer.save(author=self.request.user)
        cache.delete(POSTS_LIST_CACHE_KEY)
        logger.info("posts.create", extra={"post_id": post.id, "user_id": self.request.user.id})

    def perform_update(self, serializer):
        post = serializer.save()
        cache.delete(POSTS_LIST_CACHE_KEY)
        logger.info("posts.update", extra={"post_id": post.id, "user_id": self.request.user.id})

    def perform_destroy(self, instance):
        post_id = instance.id
        instance.delete()
        cache.delete(POSTS_LIST_CACHE_KEY)
        logger.info("posts.delete", extra={"post_id": post_id, "user_id": self.request.user.id})

        @extend_schema(
            tags=["Auth"],
            summary="Update timezone",
            description=(
                    "Updates the authenticated user's timezone. "
                    "Timezone must be a valid IANA timezone identifier."
            ),
            request=UpdateTimezoneSerializer,
            responses={
                200: OpenApiResponse(description="Timezone updated successfully"),
                400: OpenApiResponse(description="Validation error"),
                401: OpenApiResponse(description="Authentication required"),
                403: OpenApiResponse(description="Forbidden"),
                429: OpenApiResponse(description="Too many requests"),
            },
            examples=[
                OpenApiExample(
                    "Request example",
                    value={"timezone": "Asia/Almaty"},
                    request_only=True,
                ),
                OpenApiExample(
                    "Response example",
                    value={"detail": "Timezone updated successfully."},
                    response_only=True,
                ),
            ],
        )
        class UpdateTimezoneView(generics.GenericAPIView):
            User = get_user_model()

            class StatsView(APIView):
                permission_classes = [AllowAny]

                async def get_blog_counts(self):
                    total_posts = await sync_to_async(Post.objects.count)()
                    total_comments = await sync_to_async(Comment.objects.count)()
                    total_users = await sync_to_async(User.objects.count)()

                    return {
                        "total_posts": total_posts,
                        "total_comments": total_comments,
                        "total_users": total_users,
                    }

                async def fetch_exchange_rates(self, client):
                    response = await client.get("https://open.er-api.com/v6/latest/USD", timeout=10.0)
                    response.raise_for_status()
                    data = response.json()
                    rates = data.get("rates", {})

                    return {
                        "KZT": rates.get("KZT"),
                        "RUB": rates.get("RUB"),
                        "EUR": rates.get("EUR"),
                    }

                async def fetch_current_time(self, client):
                    response = await client.get(
                        "https://timeapi.io/api/time/current/zone?timeZone=Asia/Almaty",
                        timeout=10.0,
                    )
                    response.raise_for_status()
                    data = response.json()
                    return data.get("dateTime")

                async def get(self, request, *args, **kwargs):
                    # Async is used because this endpoint waits for multiple independent
                    # I/O operations. A synchronous implementation would call the external
                    # APIs one after another and increase total response time.
                    async with httpx.AsyncClient() as client:
                        blog_task = self.get_blog_counts()
                        rates_task = self.fetch_exchange_rates(client)
                        time_task = self.fetch_current_time(client)

                        blog, exchange_rates, current_time = await asyncio.gather(
                            blog_task,
                            rates_task,
                            time_task,
                        )

                    return Response(
                        {
                            "blog": blog,
                            "exchange_rates": exchange_rates,
                            "current_time": current_time,
                        }
                    )
