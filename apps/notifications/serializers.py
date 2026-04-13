from rest_framework import serializers
from .models import Notification

class NotificationSerializer(serializers.ModelSerializer):
    comment_body = serializers.CharField(source="comment.body")
    post_slug = serializers.CharField(source="post.slug")

    class Meta:
        model = Notification
        fields = ("id", "comment_body", "post_slug","is_read","created_at")
        