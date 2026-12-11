from django.contrib import admin
from .models import Employee


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('employee_id', 'full_name', 'email', 'department', 'designation', 'employment_status', 'date_of_joining')
    list_filter = ('employment_status', 'department', 'gender')
    search_fields = ('employee_id', 'full_name', 'email', 'phone')
    readonly_fields = ('employee_id', 'created_at', 'updated_at')
    list_per_page = 20
