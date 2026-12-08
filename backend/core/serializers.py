"""Convert model objects to plain dicts for JSON responses."""


def money(value):
    return float(value or 0)


def employee_dict(e):
    return {
        "id": e.id,
        "full_name": e.full_name,
        "email": e.email,
        "phone": e.phone,
        "job_title": e.job_title,
        "department_id": e.department_id,
        "department": e.department.name if e.department else "",
        "daily_rate_pkr": money(e.daily_rate_pkr),
        "joined_on": e.joined_on.isoformat() if e.joined_on else "",
        "is_active": e.is_active,
        "user_id": e.user_id,
    }


def department_dict(d):
    return {"id": d.id, "name": d.name}


def attendance_dict(a):
    return {
        "id": a.id,
        "employee_id": a.employee_id,
        "employee": a.employee.full_name,
        "date": a.date.isoformat(),
        "status": a.status,
    }


def leave_dict(l):
    return {
        "id": l.id,
        "employee_id": l.employee_id,
        "employee": l.employee.full_name,
        "start_date": l.start_date.isoformat(),
        "end_date": l.end_date.isoformat(),
        "reason": l.reason,
        "status": l.status,
    }


def salary_dict(s):
    return {
        "id": s.id,
        "employee_id": s.employee_id,
        "employee": s.employee.full_name,
        "month": s.month,
        "days_worked": float(s.days_worked),
        "daily_rate_pkr": money(s.daily_rate_pkr),
        "deductions_pkr": money(s.deductions_pkr),
        "net_pay_pkr": money(s.net_pay_pkr),
    }


def tenant_dict(t):
    return {
        "id": t.id,
        "name": t.name,
        "email": t.email,
        "phone": t.phone,
        "plan": t.plan.name,
        "subscription_expires_at": t.subscription_expires_at.isoformat() if t.subscription_expires_at else "",
        "is_blocked": t.is_blocked,
    }


def payment_dict(p):
    return {
        "id": p.id,
        "tenant": p.tenant.name,
        "tenant_id": p.tenant_id,
        "amount_pkr": money(p.amount_pkr),
        "method": p.get_method_display(),
        "reference": p.reference,
        "status": p.status,
        "created_at": p.created_at.isoformat(),
    }