from django.contrib import admin
from .models import LeaveRequest


@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    list_display = ('employee', 'leave_type', 'start_date', 'end_date', 'status', 'approved_by', 'created_at')
    list_filter = ('status', 'leave_type')
    search_fields = ('employee__full_name', 'employee__employee_id')
    date_hierarchy = 'created_at'
