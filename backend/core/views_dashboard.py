"""Dashboard totals and the printable monthly report (JSON data)."""
from django.db.models import Sum
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_GET

from .models import Attendance, Employee, Leave, Salary
from .permissions import json_login_required, tenant_of
from .serializers import salary_dict


@json_login_required
@require_GET
def dashboard(request):
    tenant = tenant_of(request)
    today = timezone.localdate()
    month = request.GET.get("month") or today.strftime("%Y-%m")
    role = request.user.role

    own_emp = Employee.objects.filter(tenant=tenant, user=request.user).first()
    if role == "employee":
        # Employees only see their own numbers
        salary_qs = Salary.objects.filter(tenant=tenant, employee=own_emp)
        return JsonResponse({
            "role": role,
            "stats": {
                "my_leaves_pending": Leave.objects.filter(tenant=tenant, employee=own_emp, status="pending").count() if own_emp else 0,
                "my_salary_total": float(salary_qs.aggregate(t=Sum("net_pay_pkr"))["t"] or 0),
            },
        })

    emp_qs = Employee.objects.filter(tenant=tenant, is_active=True)
    att_today = Attendance.objects.filter(tenant=tenant, date=today)
    month_salaries = Salary.objects.filter(tenant=tenant, month=month)
    return JsonResponse({
        "role": role,
        "month": month,
        "stats": {
            "total_employees": emp_qs.count(),
            "present_today": att_today.filter(status="present").count(),
            "absent_today": att_today.filter(status="absent").count(),
            "pending_leaves": Leave.objects.filter(tenant=tenant, status="pending").count(),
            "payroll_total": float(month_salaries.aggregate(t=Sum("net_pay_pkr"))["t"] or 0),
            "deductions_total": float(month_salaries.aggregate(t=Sum("deductions_pkr"))["t"] or 0),
        },
    })


@json_login_required
@require_GET
def monthly_report(request):
    """Data for the printable salary report of one month."""
    tenant = tenant_of(request)
    if request.user.role not in ("hr", "manager"):
        return JsonResponse({"error": "Permission denied."}, status=403)
    month = request.GET.get("month") or timezone.localdate().strftime("%Y-%m")
    rows = Salary.objects.filter(tenant=tenant, month=month).select_related("employee")
    items = [salary_dict(s) for s in rows]
    return JsonResponse({
        "month": month,
        "company": tenant.name,
        "items": items,
        "total_net": round(sum(i["net_pay_pkr"] for i in items), 2),
    })