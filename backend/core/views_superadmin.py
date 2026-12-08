"""Super admin panel API: manage tenants, plans and payments."""
import json

from django.http import JsonResponse
from django.views.decorators.http import require_http_methods

from .models import Payment, Plan, Tenant
from .permissions import super_admin_required
from .serializers import payment_dict, tenant_dict
from .views_billing import activate_subscription


def body(request):
    try:
        return json.loads(request.body or b"{}")
    except json.JSONDecodeError:
        return {}


@super_admin_required
@require_http_methods(["GET"])
def overview(request):
    return JsonResponse({
        "tenants": Tenant.objects.count(),
        "active_tenants": Tenant.objects.filter(is_blocked=False).count(),
        "pending_payments": Payment.objects.filter(status="pending").count(),
        "approved_revenue_pkr": float(sum(p.amount_pkr for p in Payment.objects.filter(status="approved"))),
    })


@super_admin_required
@require_http_methods(["GET", "PUT", "DELETE"])
def tenants(request, pk=None):
    if pk is None:
        if request.method == "GET":
            return JsonResponse({"items": [tenant_dict(t) for t in Tenant.objects.select_related("plan")]})
        return JsonResponse({"error": "Use the signup page to create tenants."}, status=405)

    tenant = Tenant.objects.filter(pk=pk).first()
    if not tenant:
        return JsonResponse({"error": "Tenant not found."}, status=404)
    if request.method == "DELETE":
        tenant.delete()
        return JsonResponse({"ok": True})
    d = body(request)
    if "is_blocked" in d:
        tenant.is_blocked = bool(d["is_blocked"])
    if d.get("plan_id"):
        plan = Plan.objects.filter(pk=d["plan_id"]).first()
        if plan:
            tenant.plan = plan
    tenant.save()
    return JsonResponse({"ok": True, "item": tenant_dict(tenant)})


@super_admin_required
@require_http_methods(["GET", "POST"])
def plans(request):
    if request.method == "GET":
        return JsonResponse({"items": [
            {"id": p.id, "name": p.name, "price_pkr": float(p.price_pkr),
             "max_employees": p.max_employees, "is_active": p.is_active}
            for p in Plan.objects.all()
        ]})
    d = body(request)
    if not d.get("name"):
        return JsonResponse({"error": "Plan name is required."}, status=400)
    plan, _ = Plan.objects.update_or_create(
        name=d["name"].strip(),
        defaults={"price_pkr": d.get("price_pkr", 6000), "max_employees": d.get("max_employees", 100),
                  "is_active": bool(d.get("is_active", True))},
    )
    return JsonResponse({"ok": True, "id": plan.id})


@super_admin_required
@require_http_methods(["GET"])
def payments(request):
    return JsonResponse({"items": [payment_dict(p) for p in Payment.objects.select_related("tenant")]})


@super_admin_required
@require_http_methods(["POST"])
def approve_payment(request, pk):
    """Approve a bank transfer (or any pending payment) and extend the subscription."""
    payment = Payment.objects.select_related("tenant").filter(pk=pk).first()
    if not payment:
        return JsonResponse({"error": "Payment not found."}, status=404)
    payment.status = "approved"
    payment.save()
    activate_subscription(payment.tenant)
    return JsonResponse({"ok": True, "item": payment_dict(payment)})


@super_admin_required
@require_http_methods(["POST"])
def reject_payment(request, pk):
    payment = Payment.objects.filter(pk=pk).first()
    if not payment:
        return JsonResponse({"error": "Payment not found."}, status=404)
    payment.status = "rejected"
    payment.save()
    return JsonResponse({"ok": True, "item": payment_dict(payment)})