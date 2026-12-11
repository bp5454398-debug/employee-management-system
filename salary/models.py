"""
Salary models — monthly salary records with bonus/deductions.
"""
from django.db import models
from employees.models import Employee


class SalaryRecord(models.Model):
    """Monthly salary record for an employee."""

    PAYMENT_STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('PAID', 'Paid'),
        ('HOLD', 'On Hold'),
    ]

    employee = models.ForeignKey(
        Employee, on_delete=models.CASCADE, related_name='salary_records',
    )
    month = models.PositiveIntegerField(help_text='1-12')
    year = models.PositiveIntegerField()
    basic_salary = models.DecimalField(max_digits=12, decimal_places=2)
    bonus = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    deductions = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    net_salary = models.DecimalField(max_digits=12, decimal_places=2, editable=False)
    payment_date = models.DateField(null=True, blank=True)
    payment_status = models.CharField(
        max_length=10, choices=PAYMENT_STATUS_CHOICES, default='PENDING',
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-year', '-month']
        unique_together = ['employee', 'month', 'year']
        verbose_name = 'Salary Record'
        verbose_name_plural = 'Salary Records'

    def __str__(self):
        return f'{self.employee.full_name} — {self.month}/{self.year} — ₹{self.net_salary:,.2f}'

    def save(self, *args, **kwargs):
        """Auto-calculate net salary."""
        self.net_salary = self.basic_salary + self.bonus - self.deductions
        super().save(*args, **kwargs)
