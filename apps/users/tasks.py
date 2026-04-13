from celery import shared_task
from django.core.mail import send_mail


@shared_task(autoretry_for=(Exception,), retry_backoff=True,max_retries=3)
def send_welcome_email(user):
    from django.contrib.auth import get_user_model
    User = get_user_model()
    user = User.objects.get(id=user.id)
    send_mail(
        "Welcome!",
        f"Hello {user.email},welcome to the blog!",
        "noreply@blog.com",
        [user.email],
    )
    