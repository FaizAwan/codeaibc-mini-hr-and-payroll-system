from django.urls import path

from . import (views_auth, views_billing, views_crud, views_dashboard,
               views_public, views_superadmin)

urlpatterns = [
    # Auth
    path("auth/csrf/", views_auth.csrf),
    path("auth/signup/", views_auth.signup),
    path("auth/login/", views_auth.login_view),
    path("auth/logout/", views_auth.logout_view),
    path("auth/me/", views_auth.me),

    # Public
    path("public/contact/", views_public.contact),

    # Dashboard and reports
    path("dashboard/", views_dashboard.dashboard),
    path("reports/monthly/", views_dashboard.monthly_report),

    # Departments
    path("departments/", views_crud.departments),
    path("departments/<int:pk>/", views_crud.department_detail),

    # Employees
    path("employees/", views_crud.employees),
    path("employees/<int:pk>/", views_crud.employee_detail),

    # Attendance
    path("attendance/", views_crud.attendance),
    path("attendance/<int:pk>/", views_crud.attendance_detail),

    # Leaves
    path("leaves/", views_crud.leaves),
    path("leaves/<int:pk>/", views_crud.leave_detail),

    # Salaries
    path("salaries/", views_crud.salaries),
    path("salaries/<int:pk>/", views_crud.salary_detail),

    # Billing
    path("billing/status/", views_billing.billing_status),
    path("billing/pay/", views_billing.submit_payment),

    # Super admin
    path("superadmin/overview/", views_superadmin.overview),
    path("superadmin/tenants/", views_superadmin.tenants),
    path("superadmin/tenants/<int:pk>/", views_superadmin.tenants),
    path("superadmin/plans/", views_superadmin.plans),
    path("superadmin/payments/", views_superadmin.payments),
    path("superadmin/payments/<int:pk>/approve/", views_superadmin.approve_payment),
    path("superadmin/payments/<int:pk>/reject/", views_superadmin.reject_payment),
]