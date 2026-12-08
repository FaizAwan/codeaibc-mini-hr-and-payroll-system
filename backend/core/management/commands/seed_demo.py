"""Creates a demo plan, a super admin and a demo company. Run: python manage.py seed_demo"""
from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from core.models import Department, Employee, Plan, Tenant, User


class Command(BaseCommand):
    help = "Create demo data for Nexora People local testing"

    def handle(self, *args, **options):
        plan, _ = Plan.objects.get_or_create(name="Standard", defaults={"price_pkr": Decimal("6000")})

        if not User.objects.filter(username="admin@codeaibc.local").exists():
            User.objects.create_superuser(
                username="admin@codeaibc.local", email="admin@codeaibc.local",
                password="Admin12345!", role=User.ROLE_SUPER_ADMIN,
            )

        tenant, created = Tenant.objects.get_or_create(
            email="demo@company.pk",
            defaults={"name": "Demo Company", "plan": plan,
                      "subscription_expires_at": timezone.now() + timedelta(days=30)},
        )
        if created:
            hr = User(username="demo@company.pk", email="demo@company.pk", role=User.ROLE_HR, tenant=tenant)
            hr.set_password("Demo12345!")
            hr.save()
            dept = Department.objects.create(tenant=tenant, name="Operations")
            Employee.objects.create(tenant=tenant, department=dept, full_name="Ali Raza",
                                    email="ali@company.pk", job_title="Officer", daily_rate_pkr=Decimal("2500"))

        self.stdout.write(self.style.SUCCESS("Nexora People demo data ready. HR login: demo@company.pk / Demo12345!"))