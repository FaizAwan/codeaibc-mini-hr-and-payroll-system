"""Blocks tenants with unpaid or expired subscriptions from the app API."""
from django.http import JsonResponse
from django.utils import timezone


class SubscriptionMiddleware:
    # Paths a tenant can still reach even when blocked (login, payments, logout)
    OPEN_PREFIXES = ("/api/auth/", "/api/public/", "/api/billing/", "/api/superadmin/")

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith("/api/") and not request.path.startswith(self.OPEN_PREFIXES):
            user = getattr(request, "user", None)
            if user and user.is_authenticated and user.tenant_id:
                tenant = user.tenant
                expired = tenant.subscription_expires_at is None or tenant.subscription_expires_at < timezone.now()
                if tenant.is_blocked or expired:
                    return JsonResponse(
                        {"error": "Subscription unpaid or expired. Please renew to continue.", "code": "SUBSCRIPTION_REQUIRED"},
                        status=402,
                    )
        return self.get_response(request)