import secrets
from django.conf import settings
from django.core.mail import send_mail
from django.urls import reverse
from .models import EmailVerification

def create_email_verification(user):
    token = secrets.token_hex(32)
    EmailVerification.objects.create(user=user, token=token)
    return token

def build_verify_url(token):
    return f"{settings.SITE_URL}/api/auth/verify?token={token}"

def send_verification_email_sync(email, verify_url):
    subject = "Verify your account"
    body = f"Click to verify: {verify_url}"
    send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [email])