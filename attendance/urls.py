"""Attendance URL configuration."""
from django.urls import path
from . import views

app_name = 'attendance'

urlpatterns = [
    path('mark/', views.mark_attendance, name='mark'),
    path('calendar/', views.attendance_calendar, name='calendar'),
    path('monthly-report/', views.monthly_report, name='monthly_report'),
]
