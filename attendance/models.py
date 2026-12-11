"""
Attendance model — daily attendance records.
"""
from django.db import models
from employees.models import Employee


class Attendance(models.Model):
    """Daily attendance record for an employee."""

    STATUS_CHOICES = [
        ('PRESENT', 'Present'),
        ('ABSENT', 'Absent'),
        ('LEAVE', 'On Leave'),
        ('LATE', 'Late Entry'),
        ('HALF_DAY', 'Half Day'),
    ]

    employee = models.ForeignKey(
        Employee, on_delete=models.CASCADE, related_name='attendance_records',
    )
    date = models.DateField(db_index=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PRESENT')
    check_in = models.TimeField(null=True, blank=True)
    check_out = models.TimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']
        unique_together = ['employee', 'date']
        verbose_name = 'Attendance Record'
        verbose_name_plural = 'Attendance Records'

    def __str__(self):
        return f'{self.employee.full_name} — {self.date} — {self.get_status_display()}'

    @property
    def hours_worked(self):
        """Calculate hours worked if both check_in and check_out are set."""
        if self.check_in and self.check_out:
            from datetime import datetime, timedelta
            dt_in = datetime.combine(self.date, self.check_in)
            dt_out = datetime.combine(self.date, self.check_out)
            if dt_out < dt_in:
                dt_out += timedelta(days=1)
            diff = dt_out - dt_in
            return round(diff.total_seconds() / 3600, 1)
        return None
