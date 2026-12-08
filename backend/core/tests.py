from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.utils import timezone

from .models import Employee, Plan, Salary, Tenant, User


class SalaryFormulaTests(TestCase):
    def test_salary_is_days_times_rate_minus_deductions(self):
        plan = Plan.objects.create(name="Test")
        tenant = Tenant.objects.create(name="T", email="t@x.pk", plan=plan)
        emp = Employee.objects.create(tenant=tenant, full_name="A", email="a@x.pk", daily_rate_pkr=Decimal("1000"))
        s = Salary.objects.create(tenant=tenant, employee=emp, month="2025-01",
                                  days_worked=Decimal("20"), daily_rate_pkr=Decimal("1000"),
                                  deductions_pkr=Decimal("500"))
        self.assertEqual(s.net_pay_pkr, Decimal("19500"))


class TenantIsolationTests(TestCase):
    def setUp(self):
        plan = Plan.objects.create(name="P")
        self.t1 = Tenant.objects.create(name="One", email="1@x.pk", plan=plan,
                                        subscription_expires_at=timezone.now() + timedelta(days=5))
        self.t2 = Tenant.objects.create(name="Two", email="2@x.pk", plan=plan,
                                        subscription_expires_at=timezone.now() + timedelta(days=5))
        self.u1 = User.objects.create_user(username="hr1@x.pk", password="Strong12345!", role="hr", tenant=self.t1)
        Employee.objects.create(tenant=self.t2, full_name="Other Company Person", email="o@x.pk")

    def test_user_cannot_list_other_tenant_employees(self):
        self.client.login(username="hr1@x.pk", password="Strong12345!")
        res = self.client.get("/api/employees/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["items"], [])

    def test_expired_tenant_is_blocked(self):
        self.t1.subscription_expires_at = timezone.now() - timedelta(days=1)
        self.t1.save()
        self.client.login(username="hr1@x.pk", password="Strong12345!")
        self.assertEqual(self.client.get("/api/employees/").status_code, 402)