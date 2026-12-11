"""
Salary views — list, create, detail, history.
"""
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DetailView

from core.mixins import AdminRequiredMixin
from core.models import ActivityLog
from .models import SalaryRecord
from .forms import SalaryRecordForm
from employees.models import Employee


class SalaryListView(LoginRequiredMixin, ListView):
    """List all salary records with filters."""
    model = SalaryRecord
    template_name = 'salary/salary_list.html'
    context_object_name = 'records'
    paginate_by = 15

    def get_queryset(self):
        qs = super().get_queryset().select_related('employee', 'employee__department')
        # Filters
        search = self.request.GET.get('search', '')
        if search:
            qs = qs.filter(employee__full_name__icontains=search)
        month = self.request.GET.get('month', '')
        if month:
            qs = qs.filter(month=month)
        year = self.request.GET.get('year', '')
        if year:
            qs = qs.filter(year=year)
        status = self.request.GET.get('status', '')
        if status:
            qs = qs.filter(payment_status=status)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['payment_status_choices'] = SalaryRecord.PAYMENT_STATUS_CHOICES
        return ctx


class SalaryCreateView(AdminRequiredMixin, CreateView):
    """Create a salary record."""
    model = SalaryRecord
    form_class = SalaryRecordForm
    template_name = 'salary/salary_form.html'
    success_url = reverse_lazy('salary:list')

    def form_valid(self, form):
        response = super().form_valid(form)
        ActivityLog.log(
            self.request.user, 'CREATE', 'SalaryRecord',
            self.object.pk,
            f'Created salary record for {self.object.employee.full_name} — {self.object.month}/{self.object.year}',
            self.request,
        )
        messages.success(self.request, 'Salary record created successfully.')
        return response


class SalaryUpdateView(AdminRequiredMixin, UpdateView):
    """Edit a salary record."""
    model = SalaryRecord
    form_class = SalaryRecordForm
    template_name = 'salary/salary_form.html'
    success_url = reverse_lazy('salary:list')

    def form_valid(self, form):
        response = super().form_valid(form)
        ActivityLog.log(
            self.request.user, 'UPDATE', 'SalaryRecord',
            self.object.pk,
            f'Updated salary record for {self.object.employee.full_name}',
            self.request,
        )
        messages.success(self.request, 'Salary record updated successfully.')
        return response


class SalaryDetailView(LoginRequiredMixin, DetailView):
    """View salary record details."""
    model = SalaryRecord
    template_name = 'salary/salary_detail.html'
    context_object_name = 'record'


class SalaryHistoryView(LoginRequiredMixin, ListView):
    """Salary history for a specific employee."""
    model = SalaryRecord
    template_name = 'salary/salary_history.html'
    context_object_name = 'records'
    paginate_by = 12

    def get_queryset(self):
        return SalaryRecord.objects.filter(
            employee_id=self.kwargs['employee_id']
        ).select_related('employee')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['employee'] = Employee.objects.get(pk=self.kwargs['employee_id'])
        return ctx
