from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()

class Command(BaseCommand):
    help = "Seed the database with test data"

    def handle(self, *args, **options):
        user , created = User.objects.get_or_create(
            email="admin@example.com",
        defaults = {"is_staff": True, "is_superuser": True },
        )
        if created:
            user.set_password("admin")
            user.save()
            self.stdout.write("Created admin user")

        self.stdout.write(self.style.SUCCESS("Seed complete"))