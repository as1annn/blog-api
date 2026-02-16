from __future__ import annotations

import os
import redis
from django.core.management.base import BaseCommand

class Command(BaseCommand):
    help = "Subscribe to Redis pub/sub channel and print messages"

    def add_arguments(self, parser):
        parser.add_argument("--channel", type=str, default="blog_events")

    def handle(self, *args, **options):
        channel: str = options["channel"]
        r = redis.from_url(os.getenv("REDIS_URL", "redis://127.0.0.1:6379/1"))
        pubsub = r.pubsub()
        pubsub.subscribe(channel)

        self.stdout.write(self.style.SUCCESS(f"Subscribed to {channel}"))
        for msg in pubsub.listen():
            if msg["type"] == "message":
                self.stdout.write(f"[{channel}] {msg['data'].decode('utf-8')}")
