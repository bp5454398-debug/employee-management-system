"""
Employee CRUD views with search, filter, sort, and pagination.
"""
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.urls import reverse_lazy
from django.db.models import Q
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from core.mixins import AdminRequiredMixin
from core.models import ActivityLog
from .models import Employee
from .forms import EmployeeForm


class EmployeeListView(LoginRequiredMixin, ListView):
    """List employees with search, filter, sort, and pagination."""
    model = Employee
    template_name = 'employees/employee_list.html'
    context_object_name = 'employees'
    paginate_by = 10

    def get_queryset(self):
        qs = super().get_queryset().select_related('department')
        # Search
        search = self.request.GET.get('search', '').strip()
        if search:
            qs = qs.filter(
                Q(full_name__icontains=search) |
                Q(employee_id__icontains=search) |
                Q(email__icontains=search) |
                Q(designation__icontains=search) |
                Q(phone__icontains=search)
            )
        # Filter by department
        dept = self.request.GET.get('department', '')
        if dept:
            qs = qs.filter(department_id=dept)
        # Filter by status
        status = self.request.GET.get('status', '')
        if status:
            qs = qs.filter(employment_status=status)
        # Filter by gender
        gender = self.request.GET.get('gender', '')
        if gender:
            qs = qs.filter(gender=gender)
        # Sort
        sort_by = self.request.GET.get('sort', '-created_at')
        allowed_sorts = ['full_name', '-full_name', 'employee_id', '-employee_id',
                         'date_of_joining', '-date_of_joining', 'salary', '-salary',
                         'created_at', '-created_at']
        if sort_by in allowed_sorts:
            qs = qs.order_by(sort_by)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        from departments.models import Department
        ctx['departments'] = Department.objects.filter(is_active=True)
        ctx['status_choices'] = Employee.STATUS_CHOICES
        ctx['gender_choices'] = Employee.GENDER_CHOICES
        ctx['current_search'] = self.request.GET.get('search', '')
        ctx['current_department'] = self.request.GET.get('department', '')
        ctx['current_status'] = self.request.GET.get('status', '')
        ctx['current_gender'] = self.request.GET.get('gender', '')
        ctx['current_sort'] = self.request.GET.get('sort', '-created_at')
        return ctx


class EmployeeDetailView(LoginRequiredMixin, DetailView):
    """Display full employee profile."""
    model = Employee
    template_name = 'employees/employee_detail.html'
    context_object_name = 'employee'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        emp = self.object
        from attendance.models import Attendance
        from leaves.models import LeaveRequest
        from salary.models import SalaryRecord
        ctx['recent_attendance'] = Attendance.objects.filter(employee=emp).order_by('-date')[:10]
        ctx['recent_leaves'] = LeaveRequest.objects.filter(employee=emp).order_by('-created_at')[:5]
        ctx['salary_records'] = SalaryRecord.objects.filter(employee=emp).order_by('-year', '-month')[:6]
        return ctx


class EmployeeCreateView(AdminRequiredMixin, CreateView):
    """Add a new employee."""
    model = Employee
    form_class = EmployeeForm
    template_name = 'employees/employee_form.html'
    success_url = reverse_lazy('employees:list')

    def form_valid(self, form):
        response = super().form_valid(form)
        ActivityLog.log(
            self.request.user, 'CREATE', 'Employee',
            self.object.pk, f'Created employee: {self.object.full_name}', self.request,
        )
        messages.success(self.request, f'Employee "{self.object.full_name}" added successfully.')
        return response


class EmployeeUpdateView(AdminRequiredMixin, UpdateView):
    """Edit an existing employee."""
    model = Employee
    form_class = EmployeeForm
    template_name = 'employees/employee_form.html'
    success_url = reverse_lazy('employees:list')

    def form_valid(self, form):
        response = super().form_valid(form)
        ActivityLog.log(
            self.request.user, 'UPDATE', 'Employee',
            self.object.pk, f'Updated employee: {self.object.full_name}', self.request,
        )
        messages.success(self.request, f'Employee "{self.object.full_name}" updated successfully.')
        return response


class EmployeeDeleteView(AdminRequiredMixin, DeleteView):
    """Delete an employee."""
    model = Employee
    success_url = reverse_lazy('employees:list')

    def post(self, request, *args, **kwargs):
        employee = self.get_object()
        ActivityLog.log(
            request.user, 'DELETE', 'Employee',
            employee.pk, f'Deleted employee: {employee.full_name}', request,
        )
        messages.success(request, f'Employee "{employee.full_name}" deleted successfully.')
        return super().post(request, *args, **kwargs)
