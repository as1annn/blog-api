from __future__ import annotations

RATE_LIMIT_EXCEEDED_DETAIL: dict[str, str] = {"detail": "Too many requests. Try again later."}

PUBLISHED_POSTS_CACHE_KEY: str = "published_posts_list_v1"
PUBLISHED_POSTS_CACHE_TTL_SECONDS: int = 60

REDIS_COMMENTS_CHANNEL: str = "comments"
