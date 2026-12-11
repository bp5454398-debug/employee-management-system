from django.contrib import admin
from .models import SalaryRecord


@admin.register(SalaryRecord)
class SalaryRecordAdmin(admin.ModelAdmin):
    list_display = ('employee', 'month', 'year', 'basic_salary', 'bonus', 'deductions', 'net_salary', 'payment_status')
    list_filter = ('payment_status', 'year', 'month')
    search_fields = ('employee__full_name', 'employee__employee_id')
