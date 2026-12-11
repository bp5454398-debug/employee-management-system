from django.contrib import admin
from .models import ActivityLog


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'target_model', 'target_id', 'timestamp')
    list_filter = ('action', 'target_model', 'timestamp')
    search_fields = ('user__username', 'details', 'target_model')
    readonly_fields = ('user', 'action', 'target_model', 'target_id', 'details', 'ip_address', 'timestamp')
    date_hierarchy = 'timestamp'
