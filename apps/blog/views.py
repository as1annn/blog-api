from __future__ import annotations

import logging
from django.core.cache import cache
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from .models import Post
from .serializers import PostSerializer
from .permissions import IsOwnerOrReadOnly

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
