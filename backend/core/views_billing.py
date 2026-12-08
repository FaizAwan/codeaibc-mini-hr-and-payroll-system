"""Subscription payments: PKR 6,000 per month via JazzCash, EasyPaisa, card or bank transfer."""
from datetime import timedelta

from django.conf import settings
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from .models import Payment
from .permissions import json_login_required, tenant_of
from .views_auth import body


@json_login_required
@require_GET
def billing_status(request):
    tenant = tenant_of(request)
    active = bool(tenant.subscription_expires_at and tenant.subscription_expires_at > timezone.now())
    return JsonResponse({
        "price_pkr": settings.SUBSCRIPTION_PRICE_PKR,
        "expires_at": tenant.subscription_expires_at.isoformat() if tenant.subscription_expires_at else "",
        "active": active and not tenant.is_blocked,
        "payments": [
            {"amount_pkr": float(p.amount_pkr), "method": p.get_method_display(),
             "status": p.status, "created_at": p.created_at.isoformat()}
            for p in tenant.payments.all()[:20]
        ],
    })


@json_login_required
@require_POST
def submit_payment(request):
    """Tenant reports a payment. Gateways confirm automatically in production;
    bank transfers wait for super admin approval."""
    d = body(request)
    method = d.get("method")
    if method not in ("jazzcash", "easypaisa", "card", "bank"):
        return JsonResponse({"error": "Choose a valid payment method."}, status=400)
    tenant = tenant_of(request)
    payment = Payment.objects.create(
        tenant=tenant,
        amount_pkr=settings.SUBSCRIPTION_PRICE_PKR,
        method=method,
        reference=(d.get("reference") or "").strip(),
        status="pending",
    )
    return JsonResponse({"ok": True, "message": "Payment submitted. Access is activated after approval.", "id": payment.id})


def activate_subscription(tenant, days=30):
    """Extend a tenant's subscription by one month. Used when a payment is approved."""
    base = tenant.subscription_expires_at if tenant.subscription_expires_at and tenant.subscription_expires_at > timezone.now() else timezone.now()
    tenant.subscription_expires_at = base + timedelta(days=days)
    tenant.is_blocked = False
    tenant.save()