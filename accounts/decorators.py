"""
Function-based decorators for role-based access control.
"""
from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def admin_required(view_func):
    """Decorator: restrict view to ADMIN users only."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')
        if request.user.role != 'ADMIN':
            messages.error(request, 'You do not have permission to access this page.')
            return redirect('dashboard:home')
        return view_func(request, *args, **kwargs)
    return wrapper


def employee_required(view_func):
    """Decorator: restrict view to EMPLOYEE users only."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')
        if request.user.role != 'EMPLOYEE':
            messages.error(request, 'You do not have permission to access this page.')
            return redirect('dashboard:home')
        return view_func(request, *args, **kwargs)
    return wrapper
