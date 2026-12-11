"""Department CRUD views."""
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView

from core.mixins import AdminRequiredMixin
from core.models import ActivityLog
from .models import Department
from .forms import DepartmentForm


class DepartmentListView(LoginRequiredMixin, ListView):
    model = Department
    template_name = 'departments/department_list.html'
    context_object_name = 'departments'
    paginate_by = 10

    def get_queryset(self):
        qs = super().get_queryset()
        search = self.request.GET.get('search', '')
        if search:
            qs = qs.filter(name__icontains=search)
        return qs


class DepartmentCreateView(AdminRequiredMixin, CreateView):
    model = Department
    form_class = DepartmentForm
    template_name = 'departments/department_form.html'
    success_url = reverse_lazy('departments:list')

    def form_valid(self, form):
        response = super().form_valid(form)
        ActivityLog.log(
            self.request.user, 'CREATE', 'Department',
            self.object.pk, f'Created department: {self.object.name}', self.request,
        )
        messages.success(self.request, f'Department "{self.object.name}" created successfully.')
        return response


class DepartmentUpdateView(AdminRequiredMixin, UpdateView):
    model = Department
    form_class = DepartmentForm
    template_name = 'departments/department_form.html'
    success_url = reverse_lazy('departments:list')

    def form_valid(self, form):
        response = super().form_valid(form)
        ActivityLog.log(
            self.request.user, 'UPDATE', 'Department',
            self.object.pk, f'Updated department: {self.object.name}', self.request,
        )
        messages.success(self.request, f'Department "{self.object.name}" updated successfully.')
        return response


class DepartmentDeleteView(AdminRequiredMixin, DeleteView):
    model = Department
    success_url = reverse_lazy('departments:list')

    def post(self, request, *args, **kwargs):
        department = self.get_object()
        ActivityLog.log(
            request.user, 'DELETE', 'Department',
            department.pk, f'Deleted department: {department.name}', request,
        )
        messages.success(request, f'Department "{department.name}" deleted successfully.')
        return super().post(request, *args, **kwargs)
