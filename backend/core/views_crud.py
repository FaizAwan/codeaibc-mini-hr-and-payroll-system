"""Generic add / edit / delete / search for tenant data.

Every query is filtered by the logged-in user's tenant, so one business
can never see or change another business's rows.
"""
import json
from datetime import date
from decimal import Decimal, InvalidOperation

from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods

from .models import Attendance, Department, Employee, Leave, Salary
from .permissions import roles_required, tenant_of
from .serializers import (attendance_dict, department_dict, employee_dict,
                          leave_dict, salary_dict)


def body(request):
    try:
        return json.loads(request.body or b"{}")
    except json.JSONDecodeError:
        return {}


def parse_decimal(value, default=Decimal("0")):
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return default


def get_or_404(model, pk, tenant):
    return model.objects.filter(pk=pk, tenant=tenant).first()


# ---------- Departments ----------
@roles_required("hr", "manager")
@require_http_methods(["GET", "POST"])
def departments(request):
    tenant = tenant_of(request)
    if request.method == "GET":
        return JsonResponse({"items": [department_dict(d) for d in Department.objects.filter(tenant=tenant)]})
    name = (body(request).get("name") or "").strip()
    if not name:
        return JsonResponse({"error": "Department name is required."}, status=400)
    obj, _ = Department.objects.get_or_create(tenant=tenant, name=name)
    return JsonResponse({"ok": True, "item": department_dict(obj)})


@roles_required("hr")
@require_http_methods(["PUT", "DELETE"])
def department_detail(request, pk):
    tenant = tenant_of(request)
    obj = get_or_404(Department, pk, tenant)
    if not obj:
        return JsonResponse({"error": "Not found."}, status=404)
    if request.method == "DELETE":
        obj.delete()
        return JsonResponse({"ok": True})
    obj.name = (body(request).get("name") or obj.name).strip()
    obj.save()
    return JsonResponse({"ok": True, "item": department_dict(obj)})


# ---------- Employees ----------
@roles_required("hr", "manager")
@require_http_methods(["GET", "POST"])
def employees(request):
    tenant = tenant_of(request)
    if request.method == "GET":
        qs = Employee.objects.filter(tenant=tenant).select_related("department")
        q = (request.GET.get("q") or "").strip()
        if q:
            qs = qs.filter(Q(full_name__icontains=q) | Q(email__icontains=q) | Q(job_title__icontains=q))
        return JsonResponse({"items": [employee_dict(e) for e in qs]})

    d = body(request)
    if not (d.get("full_name") and d.get("email")):
        return JsonResponse({"error": "Full name and email are required."}, status=400)
    dept = get_or_404(Department, d.get("department_id"), tenant) if d.get("department_id") else None
    emp = Employee.objects.create(
        tenant=tenant, department=dept,
        full_name=d["full_name"].strip(), email=d["email"].strip().lower(),
        phone=d.get("phone", ""), job_title=d.get("job_title", ""),
        daily_rate_pkr=parse_decimal(d.get("daily_rate_pkr")),
        joined_on=d.get("joined_on") or None,
    )
    return JsonResponse({"ok": True, "item": employee_dict(emp)})


@roles_required("hr")
@require_http_methods(["PUT", "DELETE"])
def employee_detail(request, pk):
    tenant = tenant_of(request)
    emp = get_or_404(Employee, pk, tenant)
    if not emp:
        return JsonResponse({"error": "Not found."}, status=404)
    if request.method == "DELETE":
        emp.delete()
        return JsonResponse({"ok": True})
    d = body(request)
    for field in ("full_name", "email", "phone", "job_title"):
        if field in d:
            setattr(emp, field, str(d[field]).strip())
    if "daily_rate_pkr" in d:
        emp.daily_rate_pkr = parse_decimal(d["daily_rate_pkr"])
    if "department_id" in d:
        emp.department = get_or_404(Department, d["department_id"], tenant) if d["department_id"] else None
    if "is_active" in d:
        emp.is_active = bool(d["is_active"])
    emp.save()
    return JsonResponse({"ok": True, "item": employee_dict(emp)})


# ---------- Attendance ----------
@roles_required("hr", "manager")
@require_http_methods(["GET", "POST"])
def attendance(request):
    tenant = tenant_of(request)
    if request.method == "GET":
        qs = Attendance.objects.filter(tenant=tenant).select_related("employee")
        q = (request.GET.get("q") or "").strip()
        if q:
            qs = qs.filter(Q(employee__full_name__icontains=q) | Q(status__icontains=q))
        return JsonResponse({"items": [attendance_dict(a) for a in qs[:500]]})

    d = body(request)
    emp = get_or_404(Employee, d.get("employee_id"), tenant)
    if not emp:
        return JsonResponse({"error": "Choose a valid employee."}, status=400)
    obj, _ = Attendance.objects.update_or_create(
        employee=emp, date=d.get("date") or date.today(),
        defaults={"tenant": tenant, "status": d.get("status", "present")},
    )
    return JsonResponse({"ok": True, "item": attendance_dict(obj)})


@roles_required("hr", "manager")
@require_http_methods(["PUT", "DELETE"])
def attendance_detail(request, pk):
    tenant = tenant_of(request)
    obj = get_or_404(Attendance, pk, tenant)
    if not obj:
        return JsonResponse({"error": "Not found."}, status=404)
    if request.method == "DELETE":
        obj.delete()
        return JsonResponse({"ok": True})
    d = body(request)
    if d.get("status"):
        obj.status = d["status"]
    if d.get("date"):
        obj.date = d["date"]
    obj.save()
    return JsonResponse({"ok": True, "item": attendance_dict(obj)})


# ---------- Leaves ----------
@roles_required("hr", "manager", "employee")
@require_http_methods(["GET", "POST"])
def leaves(request):
    tenant = tenant_of(request)
    qs = Leave.objects.filter(tenant=tenant).select_related("employee")
    if request.method == "GET":
        if request.user.role == "employee":
            qs = qs.filter(employee__user=request.user)  # employees see only their own leaves
        q = (request.GET.get("q") or "").strip()
        if q:
            qs = qs.filter(Q(employee__full_name__icontains=q) | Q(reason__icontains=q) | Q(status__icontains=q))
        return JsonResponse({"items": [leave_dict(l) for l in qs]})

    d = body(request)
    if request.user.role == "employee":
        emp = Employee.objects.filter(tenant=tenant, user=request.user).first()
    else:
        emp = get_or_404(Employee, d.get("employee_id"), tenant)
    if not emp or not (d.get("start_date") and d.get("end_date")):
        return JsonResponse({"error": "Employee, start date and end date are required."}, status=400)
    obj = Leave.objects.create(
        tenant=tenant, employee=emp,
        start_date=d["start_date"], end_date=d["end_date"],
        reason=d.get("reason", ""),
    )
    return JsonResponse({"ok": True, "item": leave_dict(obj)})


@roles_required("hr", "manager")
@require_http_methods(["PUT", "DELETE"])
def leave_detail(request, pk):
    tenant = tenant_of(request)
    obj = get_or_404(Leave, pk, tenant)
    if not obj:
        return JsonResponse({"error": "Not found."}, status=404)
    if request.method == "DELETE":
        obj.delete()
        return JsonResponse({"ok": True})
    d = body(request)
    if d.get("status") in ("pending", "approved", "rejected"):
        obj.status = d["status"]  # approve / reject
    for field in ("start_date", "end_date", "reason"):
        if field in d:
            setattr(obj, field, d[field])
    obj.save()
    return JsonResponse({"ok": True, "item": leave_dict(obj)})


# ---------- Salaries ----------
@roles_required("hr", "manager", "employee")
@require_http_methods(["GET", "POST"])
def salaries(request):
    tenant = tenant_of(request)
    qs = Salary.objects.filter(tenant=tenant).select_related("employee")
    if request.method == "GET":
        if request.user.role == "employee":
            qs = qs.filter(employee__user=request.user)
        q = (request.GET.get("q") or "").strip()
        if q:
            qs = qs.filter(Q(employee__full_name__icontains=q) | Q(month__icontains=q))
        return JsonResponse({"items": [salary_dict(s) for s in qs]})

    if request.user.role not in ("hr",):
        return JsonResponse({"error": "Only HR can create salary slips."}, status=403)
    d = body(request)
    emp = get_or_404(Employee, d.get("employee_id"), tenant)
    if not emp or not d.get("month"):
        return JsonResponse({"error": "Employee and month (YYYY-MM) are required."}, status=400)
    obj, _ = Salary.objects.update_or_create(
        employee=emp, month=d["month"],
        defaults={
            "tenant": tenant,
            "days_worked": parse_decimal(d.get("days_worked")),
            "daily_rate_pkr": parse_decimal(d.get("daily_rate_pkr", emp.daily_rate_pkr)),
            "deductions_pkr": parse_decimal(d.get("deductions_pkr")),
        },
    )
    obj.save()  # recalculates net pay
    return JsonResponse({"ok": True, "item": salary_dict(obj)})


@roles_required("hr")
@require_http_methods(["PUT", "DELETE"])
def salary_detail(request, pk):
    tenant = tenant_of(request)
    obj = get_or_404(Salary, pk, tenant)
    if not obj:
        return JsonResponse({"error": "Not found."}, status=404)
    if request.method == "DELETE":
        obj.delete()
        return JsonResponse({"ok": True})
    d = body(request)
    if "days_worked" in d:
        obj.days_worked = parse_decimal(d["days_worked"])
    if "daily_rate_pkr" in d:
        obj.daily_rate_pkr = parse_decimal(d["daily_rate_pkr"])
    if "deductions_pkr" in d:
        obj.deductions_pkr = parse_decimal(d["deductions_pkr"])
    obj.save()  # net pay = days x rate - deductions
    return JsonResponse({"ok": True, "item": salary_dict(obj)})