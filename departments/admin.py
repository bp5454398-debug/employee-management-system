from django.contrib import admin
from .models import Department


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'head', 'is_active', 'employee_count', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('name',)
