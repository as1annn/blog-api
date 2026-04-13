from celery import shared_task
from django.utils import timezone
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)


# Ретраи важны: Redis может быть временно недоступен.
@shared_task(autoretry_for=(Exception,), retry_backoff=True, max_retries=3)
def invalidate_posts_cache():
    from django.core.cache import cache
    cache.delete_pattern("posts:*")


# Ретраи важны: БД может быть под нагрузкой в момент запуска.
@shared_task(autoretry_for=(Exception,), retry_backoff=True, max_retries=3)
def publish_scheduled_posts():
    from apps.blog.models import Post
    from apps.blog.views import publish_post_event
    now = timezone.now()
    posts = Post.objects.filter(status="scheduled", publish_at__lte=now)
    for post in posts:
        post.status = "published"
        post.save(update_fields=["status"])
        publish_post_event(post)


# Ретраи важны: логирование может упасть если сервис недоступен.
@shared_task(autoretry_for=(Exception,), retry_backoff=True, max_retries=3)
def generate_daily_stats():
    from apps.blog.models import Post, Comment
    from django.contrib.auth import get_user_model
    User = get_user_model()
    since = timezone.now() - timedelta(days=1)
    logger.info(
        "Daily stats — posts: %d, comments: %d, users: %d",
        Post.objects.filter(created_at__gte=since).count(),
        Comment.objects.filter(created_at__gte=since).count(),
        User.objects.filter(date_joined__gte=since).count(),
    )