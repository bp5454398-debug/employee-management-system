"""
Attendance views — mark daily attendance, calendar view, monthly reports.
"""
import calendar
from datetime import date, timedelta
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q

from core.models import ActivityLog
from employees.models import Employee
from .models import Attendance
from .forms import AttendanceForm


@login_required
def mark_attendance(request):
    """Bulk mark attendance for all active employees on a given date."""
    today = date.today()
    selected_date = request.GET.get('date', today.isoformat())

    try:
        selected_date = date.fromisoformat(selected_date)
    except (ValueError, TypeError):
        selected_date = today

    employees = Employee.objects.filter(employment_status='ACTIVE').select_related('department')
    existing = {a.employee_id: a for a in Attendance.objects.filter(date=selected_date)}

    if request.method == 'POST' and request.user.role == 'ADMIN':
        count = 0
        for emp in employees:
            status = request.POST.get(f'status_{emp.id}', '')
            check_in = request.POST.get(f'check_in_{emp.id}', '') or None
            check_out = request.POST.get(f'check_out_{emp.id}', '') or None
            if status:
                Attendance.objects.update_or_create(
                    employee=emp, date=selected_date,
                    defaults={'status': status, 'check_in': check_in, 'check_out': check_out},
                )
                count += 1
        ActivityLog.log(
            request.user, 'CREATE', 'Attendance', '',
            f'Marked attendance for {count} employees on {selected_date}', request,
        )
        messages.success(request, f'Attendance marked for {count} employees on {selected_date}.')
        return redirect(f'/attendance/mark/?date={selected_date}')

    context = {
        'employees': employees,
        'selected_date': selected_date,
        'existing': existing,
        'status_choices': Attendance.STATUS_CHOICES,
    }
    return render(request, 'attendance/mark_attendance.html', context)


@login_required
def attendance_calendar(request):
    """Calendar view of attendance for a specific employee and month."""
    today = date.today()
    year = int(request.GET.get('year', today.year))
    month = int(request.GET.get('month', today.month))
    employee_id = request.GET.get('employee', '')

    employees = Employee.objects.filter(employment_status='ACTIVE')
    selected_employee = None
    cal_data = []

    if employee_id:
        try:
            selected_employee = Employee.objects.get(pk=employee_id)
            records = Attendance.objects.filter(
                employee=selected_employee, date__year=year, date__month=month
            )
            records_map = {r.date.day: r for r in records}

            _, num_days = calendar.monthrange(year, month)
            for day in range(1, num_days + 1):
                d = date(year, month, day)
                record = records_map.get(day)
                cal_data.append({
                    'date': d,
                    'day': day,
                    'weekday': d.weekday(),
                    'record': record,
                    'status': record.status if record else None,
                })
        except Employee.DoesNotExist:
            pass

    # Navigation
    prev_month = month - 1 if month > 1 else 12
    prev_year = year if month > 1 else year - 1
    next_month = month + 1 if month < 12 else 1
    next_year = year if month < 12 else year + 1

    context = {
        'employees': employees,
        'selected_employee': selected_employee,
        'employee_id': employee_id,
        'year': year,
        'month': month,
        'month_name': calendar.month_name[month],
        'cal_data': cal_data,
        'prev_month': prev_month,
        'prev_year': prev_year,
        'next_month': next_month,
        'next_year': next_year,
    }
    return render(request, 'attendance/attendance_calendar.html', context)


@login_required
def monthly_report(request):
    """Monthly attendance summary report."""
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
            half_day=Count('id', filter=Q(status='HALF_DAY')),
        )
        stats['total_days'] = num_days
        report_data.append({'employee': emp, 'stats': stats})

    context = {
        'report_data': report_data,
        'year': year,
        'month': month,
        'month_name': calendar.month_name[month],
        'num_days': num_days,
    }
    return render(request, 'attendance/monthly_report.html', context)
