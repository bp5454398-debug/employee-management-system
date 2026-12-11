"""
Custom middleware for the EMS project.
"""
from django.shortcuts import redirect
from django.urls import reverse


class LoginRequiredMiddleware:
    """
    Redirect unauthenticated users to the login page for all views
    except those explicitly whitelisted.
    """

    EXEMPT_URLS = [
        '/accounts/login/',
        '/accounts/register/',
        '/accounts/forgot-password/',
        '/admin/',
    ]

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not request.user.is_authenticated:
            path = request.path_info
            if not any(path.startswith(url) for url in self.EXEMPT_URLS):
                return redirect(reverse('accounts:login'))
        return self.get_response(request)
