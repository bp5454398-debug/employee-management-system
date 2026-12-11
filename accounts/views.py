"""
Authentication views — login, register, logout, password management, profile.
"""
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views import View
from django.utils.decorators import method_decorator

from core.models import ActivityLog
from .forms import LoginForm, RegisterForm, ChangePasswordForm, ForgotPasswordForm, ProfileForm
from .models import Profile


class LoginView(View):
    """Handle user login."""
    template_name = 'accounts/login.html'

    def get(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard:home')
        return render(request, self.template_name, {'form': LoginForm()})

    def post(self, request):
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            ActivityLog.log(user, 'LOGIN', details='User logged in.', request=request)
            messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
            return redirect('dashboard:home')
        messages.error(request, 'Invalid username or password.')
        return render(request, self.template_name, {'form': form})


class RegisterView(View):
    """Handle user registration."""
    template_name = 'accounts/register.html'

    def get(self, request):
        return render(request, self.template_name, {'form': RegisterForm()})

    def post(self, request):
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Create profile
            Profile.objects.create(user=user)
            ActivityLog.log(user, 'CREATE', 'User', user.pk, 'New user registered.', request)
            messages.success(request, 'Account created successfully! Please log in.')
            return redirect('accounts:login')
        return render(request, self.template_name, {'form': form})


class LogoutView(View):
    """Log the user out."""

    def get(self, request):
        if request.user.is_authenticated:
            ActivityLog.log(request.user, 'LOGOUT', details='User logged out.', request=request)
        logout(request)
        messages.info(request, 'You have been logged out.')
        return redirect('accounts:login')

    def post(self, request):
        return self.get(request)


@method_decorator(login_required, name='dispatch')
class ChangePasswordView(View):
    """Handle password change for authenticated users."""
    template_name = 'accounts/change_password.html'

    def get(self, request):
        return render(request, self.template_name, {'form': ChangePasswordForm(request.user)})

    def post(self, request):
        form = ChangePasswordForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            ActivityLog.log(user, 'UPDATE', 'User', user.pk, 'Password changed.', request)
            messages.success(request, 'Your password has been changed successfully.')
            return redirect('dashboard:home')
        return render(request, self.template_name, {'form': form})


class ForgotPasswordView(View):
    """Initiate password reset via email."""
    template_name = 'accounts/forgot_password.html'

    def get(self, request):
        return render(request, self.template_name, {'form': ForgotPasswordForm()})

    def post(self, request):
        form = ForgotPasswordForm(request.POST)
        if form.is_valid():
            form.save(request=request)
            messages.success(request, 'Password reset instructions have been sent to your email.')
            return redirect('accounts:login')
        return render(request, self.template_name, {'form': form})


@method_decorator(login_required, name='dispatch')
class ProfileView(View):
    """View and edit user profile."""
    template_name = 'accounts/profile.html'

    def get(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        form = ProfileForm(instance=profile)
        return render(request, self.template_name, {'form': form, 'profile': profile})

    def post(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            # Update user-level fields
            user = request.user
            user.first_name = form.cleaned_data.get('first_name', user.first_name)
            user.last_name = form.cleaned_data.get('last_name', user.last_name)
            user.email = form.cleaned_data.get('email', user.email)
            user.phone = form.cleaned_data.get('phone', user.phone)
            if form.cleaned_data.get('profile_image'):
                user.profile_image = form.cleaned_data['profile_image']
            user.save()
            ActivityLog.log(user, 'UPDATE', 'Profile', profile.pk, 'Profile updated.', request)
            messages.success(request, 'Profile updated successfully.')
            return redirect('accounts:profile')
        return render(request, self.template_name, {'form': form, 'profile': profile})
