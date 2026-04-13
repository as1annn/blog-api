from __future__ import annotations

import asyncio
import json
import logging
import os

import redis.asyncio as aioredis
from django.core.cache import cache
from django.http import StreamingHttpResponse
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from .models import Post, Comment
from .permissions import IsOwnerOrReadOnly
from .serializers import PostSerializer, CommentSerializer
from .throttles import PostCreateThrottle

logger = logging.getLogger(__name__)

POSTS_LIST_CACHE_KEY = "posts:list:v1"
POSTS_LIST_TTL_SECONDS = 60


class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.select_related("author").all().order_by("-created_at")
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]
    throttle_classes = [PostCreateThrottle]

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
        from apps.blog.tasks import invalidate_posts_cache
        invalidate_posts_cache.delay()
        if post.status == Post.PostStatus.PUBLISHED:
            publish_post_event(post)
        logger.info("posts.create", extra={"post_id": post.id, "user_id": self.request.user.id})

    def perform_update(self, serializer):
        post = serializer.save()
        cache.delete(POSTS_LIST_CACHE_KEY)
        from apps.blog.tasks import invalidate_posts_cache
        invalidate_posts_cache.delay()
        if post.status == Post.PostStatus.PUBLISHED:
            publish_post_event(post)
        logger.info("posts.update", extra={"post_id": post.id, "user_id": self.request.user.id})

    def perform_destroy(self, instance):
        post_id = instance.id
        instance.delete()
        cache.delete(POSTS_LIST_CACHE_KEY)
        from apps.blog.tasks import invalidate_posts_cache
        invalidate_posts_cache.delay()
        logger.info("posts.delete", extra={"post_id": post_id, "user_id": self.request.user.id})


class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        return Comment.objects.filter(
            post__slug=self.kwargs["post_slug"]
        ).select_related("author")

    def perform_create(self, serializer):
        from apps.notifications.tasks import process_new_comment
        post = Post.objects.get(slug=self.kwargs["post_slug"])
        comment = serializer.save(author=self.request.user, post=post)
        process_new_comment.delay(comment.id)


# SSE подходит здесь т.к. поток однонаправленный (сервер → клиент).
# WebSocket нужен только когда клиент тоже отправляет данные.
async def post_stream(request):
    async def event_stream():
        r = await aioredis.from_url(
            os.environ.get("BLOG_REDIS_URL", "redis://127.0.0.1:6379/0")
        )
        pubsub = r.pubsub()
        await pubsub.subscribe("posts:published")
        try:
            async for message in pubsub.listen():
                if message["type"] == "message":
                    yield f"data: {message['data'].decode()}\n\n"
                await asyncio.sleep(0)
        finally:
            await pubsub.unsubscribe("posts:published")
            await r.aclose()

    return StreamingHttpResponse(event_stream(), content_type="text/event-stream")


def publish_post_event(post):
    import redis as sync_redis
    r = sync_redis.from_url(
        os.environ.get("BLOG_REDIS_URL", "redis://127.0.0.1:6379/0")
    )
    data = {
        "post_id": str(post.id),
        "title": post.title,
        "slug": post.slug,
        "author": {"id": str(post.author.id), "email": post.author.email},
        "published_at": post.updated_at.isoformat(),
    }
    r.publish("posts:published", json.dumps(data))