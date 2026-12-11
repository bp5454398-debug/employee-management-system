"""
Leave management views — apply, view, approve, reject, history.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.core.paginator import Paginator

from core.models import ActivityLog
from .models import LeaveRequest
from .forms import LeaveRequestForm, LeaveResponseForm
from employees.models import Employee


@login_required
def apply_leave(request):
    """Employee applies for leave."""
    # Find the employee linked to the current user
    try:
        employee = Employee.objects.get(user=request.user)
    except Employee.DoesNotExist:
        employee = None

    if request.method == 'POST':
        form = LeaveRequestForm(request.POST)
        if form.is_valid():
            leave = form.save(commit=False)
            if employee:
                leave.employee = employee
            else:
                # Admin applying on behalf — pick from POST or fallback
                emp_id = request.POST.get('employee')
                if emp_id:
                    leave.employee = get_object_or_404(Employee, pk=emp_id)
                else:
                    messages.error(request, 'No employee account linked. Please contact admin.')
                    return render(request, 'leaves/apply_leave.html', {'form': form})
            leave.save()
            ActivityLog.log(
                request.user, 'CREATE', 'LeaveRequest', leave.pk,
                f'{leave.employee.full_name} applied for {leave.get_leave_type_display()}', request,
            )
            messages.success(request, 'Leave application submitted successfully.')
            return redirect('leaves:my_leaves')
    else:
        form = LeaveRequestForm()

    employees = Employee.objects.filter(employment_status='ACTIVE') if request.user.role == 'ADMIN' else None
    return render(request, 'leaves/apply_leave.html', {
        'form': form,
        'employee': employee,
        'employees': employees,
    })


@login_required
def my_leaves(request):
    """View leave requests for the current user's linked employee."""
    try:
        employee = Employee.objects.get(user=request.user)
        leave_list = LeaveRequest.objects.filter(employee=employee)
    except Employee.DoesNotExist:
        leave_list = LeaveRequest.objects.none()

    paginator = Paginator(leave_list, 10)
    page = paginator.get_page(request.GET.get('page'))
    return render(request, 'leaves/my_leaves.html', {'page_obj': page, 'leaves': page})


@login_required
def leave_list(request):
    """Admin view — list all leave requests with filters."""
    if request.user.role != 'ADMIN':
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')

    qs = LeaveRequest.objects.select_related('employee', 'employee__department').all()

    status_filter = request.GET.get('status', '')
    if status_filter:
        qs = qs.filter(status=status_filter)

    search = request.GET.get('search', '')
    if search:
        qs = qs.filter(employee__full_name__icontains=search)

    paginator = Paginator(qs, 10)
    page = paginator.get_page(request.GET.get('page'))
    return render(request, 'leaves/leave_list.html', {
        'page_obj': page,
        'leaves': page,
        'current_status': status_filter,
        'current_search': search,
        'status_choices': LeaveRequest.STATUS_CHOICES,
    })


@login_required
def respond_leave(request, pk):
    """Admin approves or rejects a leave request."""
    if request.user.role != 'ADMIN':
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')

    leave = get_object_or_404(LeaveRequest, pk=pk)

    if request.method == 'POST':
        form = LeaveResponseForm(request.POST)
        if form.is_valid():
            leave.status = form.cleaned_data['action']
            leave.admin_remarks = form.cleaned_data.get('admin_remarks', '')
            leave.approved_by = request.user
            leave.response_date = timezone.now()
            leave.save()
            action = 'APPROVE' if leave.status == 'APPROVED' else 'REJECT'
            ActivityLog.log(
                request.user, action, 'LeaveRequest', leave.pk,
                f'{leave.get_status_display()} leave for {leave.employee.full_name}', request,
            )
            messages.success(request, f'Leave request {leave.get_status_display().lower()}.')
            return redirect('leaves:list')
    else:
        form = LeaveResponseForm()

    return render(request, 'leaves/respond_leave.html', {'form': form, 'leave': leave})
