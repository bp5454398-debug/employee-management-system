"""Salary URL configuration."""
from django.urls import path
from . import views

app_name = 'salary'

urlpatterns = [
    path('', views.SalaryListView.as_view(), name='list'),
    path('add/', views.SalaryCreateView.as_view(), name='create'),
    path('<int:pk>/', views.SalaryDetailView.as_view(), name='detail'),
    path('<int:pk>/edit/', views.SalaryUpdateView.as_view(), name='update'),
    path('history/<int:employee_id>/', views.SalaryHistoryView.as_view(), name='history'),
]
