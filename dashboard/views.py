"""
Dashboard views — aggregated statistics and chart data.
"""
import json
from datetime import date, timedelta
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Count, Q, Sum

from employees.models import Employee
from departments.models import Department
from attendance.models import Attendance
from leaves.models import LeaveRequest
from salary.models import SalaryRecord
from core.models import ActivityLog


@login_required
def dashboard(request):
    """Main dashboard with all statistics."""
    today = date.today()
    first_of_month = today.replace(day=1)

    # ── Stat Cards ────────────────────────────────────────────
    total_employees = Employee.objects.count()
    active_employees = Employee.objects.filter(employment_status='ACTIVE').count()
    total_departments = Department.objects.filter(is_active=True).count()
    new_this_month = Employee.objects.filter(date_of_joining__gte=first_of_month).count()

    # ── Attendance overview (today) ───────────────────────────
    today_attendance = Attendance.objects.filter(date=today)
    present_today = today_attendance.filter(status='PRESENT').count()
    absent_today = today_attendance.filter(status='ABSENT').count()
    late_today = today_attendance.filter(status='LATE').count()
    on_leave_today = today_attendance.filter(status='LEAVE').count()

    # ── Pending leaves ────────────────────────────────────────
    pending_leaves = LeaveRequest.objects.filter(status='PENDING').count()

    # ── Department distribution (for Chart.js) ────────────────
    dept_data = (
        Department.objects.filter(is_active=True)
        .annotate(emp_count=Count('employees'))
        .values('name', 'emp_count')
    )
    dept_labels = [d['name'] for d in dept_data]
    dept_counts = [d['emp_count'] for d in dept_data]

    # ── Gender distribution ───────────────────────────────────
    gender_data = (
        Employee.objects.values('gender')
        .annotate(count=Count('id'))
    )
    gender_map = {'M': 'Male', 'F': 'Female', 'O': 'Other'}
    gender_labels = [gender_map.get(g['gender'], g['gender']) for g in gender_data]
    gender_counts = [g['count'] for g in gender_data]

    # ── Recent Activities ─────────────────────────────────────
    recent_activities = ActivityLog.objects.select_related('user')[:10]

    # ── Salary summary ────────────────────────────────────────
    total_payroll = SalaryRecord.objects.filter(
        year=today.year, month=today.month
    ).aggregate(total=Sum('net_salary'))['total'] or 0

    context = {
        'total_employees': total_employees,
        'active_employees': active_employees,
        'total_departments': total_departments,
        'new_this_month': new_this_month,
        'present_today': present_today,
        'absent_today': absent_today,
        'late_today': late_today,
        'on_leave_today': on_leave_today,
        'pending_leaves': pending_leaves,
        'total_payroll': total_payroll,
        'dept_labels': json.dumps(dept_labels),
        'dept_counts': json.dumps(dept_counts),
        'gender_labels': json.dumps(gender_labels),
        'gender_counts': json.dumps(gender_counts),
        'recent_activities': recent_activities,
    }
    return render(request, 'dashboard/dashboard.html', context)


@login_required
def chart_data(request):
    """JSON endpoint for AJAX chart updates."""
    chart_type = request.GET.get('type', 'department')

    if chart_type == 'department':
        data = (
            Department.objects.filter(is_active=True)
            .annotate(emp_count=Count('employees'))
            .values('name', 'emp_count')
        )
        return JsonResponse({
            'labels': [d['name'] for d in data],
            'data': [d['emp_count'] for d in data],
        })
    elif chart_type == 'gender':
        data = Employee.objects.values('gender').annotate(count=Count('id'))
        gender_map = {'M': 'Male', 'F': 'Female', 'O': 'Other'}
        return JsonResponse({
            'labels': [gender_map.get(d['gender'], d['gender']) for d in data],
            'data': [d['count'] for d in data],
        })
    elif chart_type == 'attendance':
        today = date.today()
        att = Attendance.objects.filter(date=today)
        return JsonResponse({
            'labels': ['Present', 'Absent', 'Late', 'On Leave'],
            'data': [
                att.filter(status='PRESENT').count(),
                att.filter(status='ABSENT').count(),
                att.filter(status='LATE').count(),
                att.filter(status='LEAVE').count(),
            ],
        })

    return JsonResponse({'error': 'Unknown chart type'}, status=400)
