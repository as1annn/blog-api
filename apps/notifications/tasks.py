from xml.dom.minidom import Comment

from celery import shared_task
from django.utils import timezone
from datetime import timedelta

from apps.blog.models import Comment


@shared_task(autoretry_for=(Exception,),retry_backoff=True, max_retries=3)
def process_new_comment(comment_id):
    from apps.blog.models import Comment
    from apps.notifications.models import Notification
    from asgiref.sync import async_to_sync
    from channels.layers import get_channel_layer

    comment = Comment.objects.select_related(
        "author", "post__author"
    ).get(id=comment_id)

    if comment.post.author != comment.author:
        Notification.objects.create(
            recipient=comment.post.author,
            comment=comment,
        )

    channel_layer = get_channel_layer()
    data={
        "comment_id" : str(comment_id),
        "author":{"id":str(comment.author.id),"email":comment.author.email},
        "body":comment.body,
        "created_at":comment.created_at.isoformat(),
    }
    async_to_sync(channel_layer.group_send)(
        f"post_{comment.post.slug}_comments",
        {"type":"new_comment","data":data},
    )

    @shared_task(autoretry_for=(Exception,),retry_backoff=True, max_retries=3)
    def clear_expired_notifications():
        from apps.notifications.models import Notification
        cutoff = timezone.now() - timedelta(days=30)
        Notification.objects.filter(created_at__lt=cutoff).delete()



# Create your tests here.
