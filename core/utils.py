"""
Shared utility functions for the EMS project.
"""
from django.core.mail import send_mail
from django.conf import settings


def send_notification_email(subject, message, recipient_list):
    """Send an email notification (uses console backend in dev)."""
    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL if hasattr(settings, 'DEFAULT_FROM_EMAIL') else 'noreply@ems.local',
        recipient_list=recipient_list,
        fail_silently=True,
    )


def get_client_ip(request):
    """Extract client IP from request headers."""
    x_forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded:
        return x_forwarded.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '')
