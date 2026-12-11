"""
Reusable CBV mixins for role-based access control.
"""
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import redirect
from django.contrib import messages


class AdminRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Only allow users with ADMIN role."""

    def test_func(self):
        return self.request.user.role == 'ADMIN'

    def handle_no_permission(self):
        messages.error(self.request, 'You do not have permission to access this page.')
        return redirect('dashboard:home')


class EmployeeRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Only allow users with EMPLOYEE role."""

    def test_func(self):
        return self.request.user.role == 'EMPLOYEE'

    def handle_no_permission(self):
        messages.error(self.request, 'You do not have permission to access this page.')
        return redirect('dashboard:home')
