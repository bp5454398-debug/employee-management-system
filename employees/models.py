"""
Employee model — the central entity of the EMS.
"""
from django.db import models
from django.conf import settings
from departments.models import Department


class Employee(models.Model):
    """Employee record with all personal and professional details."""

    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]

    STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('INACTIVE', 'Inactive'),
        ('ON_LEAVE', 'On Leave'),
        ('TERMINATED', 'Terminated'),
        ('RESIGNED', 'Resigned'),
    ]

    BLOOD_GROUP_CHOICES = [
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'),
        ('O+', 'O+'), ('O-', 'O-'),
    ]

    # Auto-generated employee ID (e.g. EMP-0001)
    employee_id = models.CharField(max_length=20, unique=True, editable=False)

    # Personal information
    profile_picture = models.ImageField(
        upload_to='employee_photos/', blank=True, null=True,
        default='employee_photos/default_avatar.png',
    )
    full_name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    address = models.TextField(blank=True)

    # Professional information
    department = models.ForeignKey(
        Department, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='employees',
    )
    designation = models.CharField(max_length=100)
    manager = models.ForeignKey(
        'self', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='subordinates',
    )
    salary = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    date_of_joining = models.DateField()
    employment_status = models.CharField(
        max_length=15, choices=STATUS_CHOICES, default='ACTIVE',
    )

    # Additional details
    emergency_contact = models.CharField(max_length=20, blank=True)
    blood_group = models.CharField(
        max_length=5, choices=BLOOD_GROUP_CHOICES, blank=True,
    )
    skills = models.TextField(blank=True, help_text='Comma-separated skills.')
    notes = models.TextField(blank=True)

    # Linked user account (optional)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='employee_profile',
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Employee'
        verbose_name_plural = 'Employees'

    def __str__(self):
        return f'{self.employee_id} — {self.full_name}'

    def save(self, *args, **kwargs):
        """Auto-generate employee_id on first save."""
        if not self.employee_id:
            last = Employee.objects.order_by('-id').first()
            next_num = (last.id + 1) if last else 1
            self.employee_id = f'EMP-{next_num:04d}'
        super().save(*args, **kwargs)

    @property
    def skills_list(self):
        """Return skills as a list."""
        if self.skills:
            return [s.strip() for s in self.skills.split(',') if s.strip()]
        return []
