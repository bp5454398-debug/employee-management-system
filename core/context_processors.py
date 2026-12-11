"""
Global context processors — inject shared data into every template.
"""
from leaves.models import LeaveRequest


def global_context(request):
    """Provide sidebar counts and user role info to all templates."""
    context = {
        'app_name': 'EMS Pro',
    }
    if request.user.is_authenticated:
        context['is_admin'] = request.user.role == 'ADMIN'
        context['is_employee'] = request.user.role == 'EMPLOYEE'
        # Pending leave count (for admin badge)
        if request.user.role == 'ADMIN':
            context['pending_leaves_count'] = LeaveRequest.objects.filter(
                status='PENDING'
            ).count()
        else:
            context['pending_leaves_count'] = 0
    return context
