from __future__ import annotations
from rest_framework import serializers
from .models import Post, Comment


class PostSerializer(serializers.ModelSerializer):
    author_id = serializers.IntegerField(source="author.id", read_only=True)

    class Meta:
        model = Post
        fields = ["id", "author_id", "title", "slug", "body", "status", "publish_at", "created_at", "updated_at"]
        read_only_fields = ["id", "author_id", "slug", "created_at", "updated_at"]


class CommentSerializer(serializers.ModelSerializer):
    author_email = serializers.EmailField(source="author.email", read_only=True)

    class Meta:
        model = Comment
        fields = ["id", "author_email", "body", "created_at"]
        read_only_fields = ["id", "author_email", "created_at"]