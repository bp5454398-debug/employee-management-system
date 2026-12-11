"""Leaves URL configuration."""
from django.urls import path
from . import views

app_name = 'leaves'

urlpatterns = [
    path('apply/', views.apply_leave, name='apply'),
    path('my-leaves/', views.my_leaves, name='my_leaves'),
    path('', views.leave_list, name='list'),
    path('<int:pk>/respond/', views.respond_leave, name='respond'),
]
