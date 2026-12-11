"""
Report generation views — Employee, Attendance, Leave, Department.
Supports CSV, Excel, and PDF export.
"""
import csv
import io
import calendar
from datetime import date

from django.shortcuts import render
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.template.loader import get_template
from django.db.models import Count, Q, Sum

from core.models import ActivityLog
from employees.models import Employee
from departments.models import Department
from attendance.models import Attendance
from leaves.models import LeaveRequest
from salary.models import SalaryRecord


@login_required
def report_dashboard(request):
    """Report type selection page."""
    return render(request, 'reports/report_dashboard.html')


# ── Employee Report ───────────────────────────────────────────────

@login_required
def employee_report(request):
    """Generate employee report with filters."""
    qs = Employee.objects.select_related('department').all()

    department = request.GET.get('department', '')
    status = request.GET.get('status', '')
    if department:
        qs = qs.filter(department_id=department)
    if status:
        qs = qs.filter(employment_status=status)

    export = request.GET.get('export', '')
    if export == 'csv':
        return _export_employee_csv(qs)
    elif export == 'excel':
        return _export_employee_excel(qs)
    elif export == 'pdf':
        return _export_employee_pdf(qs)

    context = {
        'employees': qs,
        'departments': Department.objects.filter(is_active=True),
        'status_choices': Employee.STATUS_CHOICES,
        'current_department': department,
        'current_status': status,
        'report_type': 'Employee Report',
    }
    return render(request, 'reports/employee_report.html', context)


def _export_employee_csv(queryset):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="employee_report.csv"'
    writer = csv.writer(response)
    writer.writerow(['Employee ID', 'Name', 'Email', 'Phone', 'Department', 'Designation', 'Status', 'Joining Date'])
    for emp in queryset:
        writer.writerow([
            emp.employee_id, emp.full_name, emp.email, emp.phone,
            emp.department.name if emp.department else '-',
            emp.designation, emp.get_employment_status_display(),
            emp.date_of_joining.strftime('%Y-%m-%d'),
        ])
    return response


def _export_employee_excel(queryset):
    try:
        from openpyxl import Workbook
        wb = Workbook()
        ws = wb.active
        ws.title = 'Employee Report'
        headers = ['Employee ID', 'Name', 'Email', 'Phone', 'Department', 'Designation', 'Status', 'Joining Date']
        ws.append(headers)
        for emp in queryset:
            ws.append([
                emp.employee_id, emp.full_name, emp.email, emp.phone,
                emp.department.name if emp.department else '-',
                emp.designation, emp.get_employment_status_display(),
                emp.date_of_joining.strftime('%Y-%m-%d'),
            ])
        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="employee_report.xlsx"'
        wb.save(response)
        return response
    except ImportError:
        return HttpResponse('openpyxl is not installed.', status=500)


def _export_employee_pdf(queryset):
    try:
        from xhtml2pdf import pisa
        template = get_template('reports/pdf/employee_report_pdf.html')
        html = template.render({'employees': queryset, 'title': 'Employee Report'})
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="employee_report.pdf"'
        pisa.CreatePDF(io.BytesIO(html.encode('utf-8')), dest=response)
        return response
    except ImportError:
        return HttpResponse('xhtml2pdf is not installed.', status=500)


# ── Attendance Report ─────────────────────────────────────────────

@login_required
def attendance_report(request):
    """Generate attendance report for a month."""
    today = date.today()
    year = int(request.GET.get('year', today.year))
    month = int(request.GET.get('month', today.month))

    employees = Employee.objects.filter(employment_status='ACTIVE').select_related('department')
    _, num_days = calendar.monthrange(year, month)

    report_data = []
    for emp in employees:
        records = Attendance.objects.filter(employee=emp, date__year=year, date__month=month)
        stats = records.aggregate(
            present=Count('id', filter=Q(status='PRESENT')),
            absent=Count('id', filter=Q(status='ABSENT')),
            leave=Count('id', filter=Q(status='LEAVE')),
            late=Count('id', filter=Q(status='LATE')),
        )
        report_data.append({'employee': emp, 'stats': stats})

    export = request.GET.get('export', '')
    if export == 'csv':
        return _export_attendance_csv(report_data, month, year)

    context = {
        'report_data': report_data,
        'year': year,
        'month': month,
        'month_name': calendar.month_name[month],
        'report_type': 'Attendance Report',
    }
    return render(request, 'reports/attendance_report.html', context)


def _export_attendance_csv(report_data, month, year):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="attendance_report_{month}_{year}.csv"'
    writer = csv.writer(response)
    writer.writerow(['Employee ID', 'Name', 'Department', 'Present', 'Absent', 'Leave', 'Late'])
    for item in report_data:
        emp = item['employee']
        s = item['stats']
        writer.writerow([
            emp.employee_id, emp.full_name,
            emp.department.name if emp.department else '-',
            s['present'], s['absent'], s['leave'], s['late'],
        ])
    return response


# ── Leave Report ──────────────────────────────────────────────────

@login_required
def leave_report(request):
    """Leave statistics report."""
    qs = LeaveRequest.objects.select_related('employee', 'employee__department').all()

    status = request.GET.get('status', '')
    if status:
        qs = qs.filter(status=status)

    export = request.GET.get('export', '')
    if export == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="leave_report.csv"'
        writer = csv.writer(response)
        writer.writerow(['Employee', 'Type', 'Start', 'End', 'Days', 'Status'])
        for lv in qs:
            writer.writerow([
                lv.employee.full_name, lv.get_leave_type_display(),
                lv.start_date, lv.end_date, lv.duration_days, lv.get_status_display(),
            ])
        return response

    context = {
        'leaves': qs,
        'status_choices': LeaveRequest.STATUS_CHOICES,
        'current_status': status,
        'report_type': 'Leave Report',
    }
    return render(request, 'reports/leave_report.html', context)


# ── Department Report ─────────────────────────────────────────────

@login_required
def department_report(request):
    """Department-wise statistics."""
    departments = Department.objects.filter(is_active=True).annotate(
        emp_count=Count('employees'),
        active_count=Count('employees', filter=Q(employees__employment_status='ACTIVE')),
    )

    export = request.GET.get('export', '')
    if export == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="department_report.csv"'
        writer = csv.writer(response)
        writer.writerow(['Department', 'Head', 'Total Employees', 'Active Employees'])
        for dept in departments:
            writer.writerow([
                dept.name, dept.head.full_name if dept.head else '-',
                dept.emp_count, dept.active_count,
            ])
        return response

    context = {
        'departments': departments,
        'report_type': 'Department Report',
    }
    return render(request, 'reports/department_report.html', context)
