"""Sign up, login, logout, current user and password hashing."""
import json
from datetime import timedelta

from django.contrib.auth import authenticate, login, logout
from django.db import transaction
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST

from .models import Plan, Tenant, User


def body(request):
    try:
        return json.loads(request.body or b"{}")
    except json.JSONDecodeError:
        return {}


@ensure_csrf_cookie
@require_GET
def csrf(request):
    return JsonResponse({"ok": True})


@require_POST
def signup(request):
    """A business signs up. It gets a 14-day trial until payment is approved."""
    d = body(request)
    company = (d.get("company") or "").strip()
    email = (d.get("email") or "").strip().lower()
    password = d.get("password") or ""
    full_name = (d.get("full_name") or "").strip()
    if not (company and email and password and full_name):
        return JsonResponse({"error": "All fields are required."}, status=400)
    if len(password) < 8:
        return JsonResponse({"error": "Password must be at least 8 characters."}, status=400)
    if Tenant.objects.filter(email=email).exists() or User.objects.filter(username=email).exists():
        return JsonResponse({"error": "This email is already registered."}, status=400)

    plan = Plan.objects.filter(is_active=True).first()
    with transaction.atomic():
        tenant = Tenant.objects.create(
            name=company, email=email, plan=plan,
            subscription_expires_at=timezone.now() + timedelta(days=14),
        )
        user = User(username=email, email=email, role=User.ROLE_HR, tenant=tenant, first_name=full_name)
        user.set_password(password)  # hashed with PBKDF2, never stored in plain text
        user.save()
    return JsonResponse({"ok": True, "message": "Account created. Please log in and pay to keep access after the trial."})


@require_POST
def login_view(request):
    d = body(request)
    email = (d.get("email") or "").strip().lower()
    password = d.get("password") or ""
    user = authenticate(request, username=email, password=password)
    if user is None:
        return JsonResponse({"error": "Wrong email or password."}, status=401)
    login(request, user)
    return JsonResponse({"ok": True, "user": user_payload(user)})


@require_POST
def logout_view(request):
    logout(request)
    return JsonResponse({"ok": True})


def me(request):
    if not request.user.is_authenticated:
        return JsonResponse({"user": None})
    return JsonResponse({"user": user_payload(request.user)})


def user_payload(user):
    t = user.tenant
    return {
        "id": user.id,
        "name": user.first_name or user.username,
        "email": user.email,
        "role": user.role,
        "tenant_id": user.tenant_id,
        "company": t.name if t else "",
        "subscription_expires_at": t.subscription_expires_at.isoformat() if t and t.subscription_expires_at else "",
    }