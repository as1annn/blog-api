from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils import translation


def send_welcome_email(user):
    """
    The user's saved language is activated explicitly so the email language
    does not depend on the current request language.
    """
    with translation.override(user.preferred_language):
        subject = render_to_string("emails/welcome/subject.txt", {"user": user}).strip()
        body = render_to_string("emails/welcome/body.txt", {"user": user})

        send_mail(
            subject=subject,
            message=body,
            from_email=None,
            recipient_list=[user.email],
        )