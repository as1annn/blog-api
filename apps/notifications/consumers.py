import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from rest_framework_simplejwt.tokens import AccessToken
from django.contrib.auth import get_user_model
from apps.blog.models import Post

User = get_user_model()


class CommentConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        slug = self.scope["url_route"]["kwargs"]["slug"]
        query_string = self.scope["query_string"].decode()
        params = dict(x.split("=") for x in query_string.split("&") if "=" in x)
        token = params.get("token")

        user = await self.authenticate(token)
        if not user:
            await self.close(code=4001)
            return

        exists = await self.post_exists(slug)
        if not exists:
            await self.close(code=4004)
            return

        self.group_name = f"post_{slug}_comments"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, "group_name"):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def new_comment(self, event):
        await self.send(text_data=json.dumps(event["data"]))

    @database_sync_to_async
    def authenticate(self, token):
        try:
            data = AccessToken(token)
            return User.objects.get(id=data["user_id"])
        except Exception:
            return None

    @database_sync_to_async
    def post_exists(self, slug):
        return Post.objects.filter(slug=slug).exists()