"""
Core models — Activity Log for audit trail.
"""
from django.conf import settings
from django.db import models


class ActivityLog(models.Model):
    """Records user actions throughout the system for audit purposes."""

    ACTION_CHOICES = [
        ('CREATE', 'Created'),
        ('UPDATE', 'Updated'),
        ('DELETE', 'Deleted'),
        ('LOGIN', 'Logged In'),
        ('LOGOUT', 'Logged Out'),
        ('APPROVE', 'Approved'),
        ('REJECT', 'Rejected'),
        ('EXPORT', 'Exported'),
        ('OTHER', 'Other'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='activity_logs',
    )
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    target_model = models.CharField(
        max_length=100, blank=True,
        help_text='The model/entity that was affected.',
    )
    target_id = models.CharField(
        max_length=50, blank=True,
        help_text='The primary key of the affected object.',
    )
    details = models.TextField(blank=True, help_text='Human-readable description.')
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-timestamp']
        verbose_name = 'Activity Log'
        verbose_name_plural = 'Activity Logs'

    def __str__(self):
        return f'{self.user} — {self.get_action_display()} {self.target_model} @ {self.timestamp:%Y-%m-%d %H:%M}'

    @classmethod
    def log(cls, user, action, target_model='', target_id='', details='', request=None):
        """Convenience factory method to create a log entry."""
        ip = None
        if request:
            ip = request.META.get('HTTP_X_FORWARDED_FOR', request.META.get('REMOTE_ADDR', ''))
            if ip and ',' in ip:
                ip = ip.split(',')[0].strip()
        return cls.objects.create(
            user=user,
            action=action,
            target_model=target_model,
            target_id=str(target_id),
            details=details,
            ip_address=ip,
        )
