"""Reports URL configuration."""
from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    path('', views.report_dashboard, name='dashboard'),
    path('employees/', views.employee_report, name='employee_report'),
    path('attendance/', views.attendance_report, name='attendance_report'),
    path('leaves/', views.leave_report, name='leave_report'),
    path('departments/', views.department_report, name='department_report'),
]
