"""Public endpoints: contact form and landing info (no login needed)."""
import json

from django.http import JsonResponse
from django.views.decorators.http import require_POST

from .models import ContactMessage


@require_POST
def contact(request):
    try:
        d = json.loads(request.body or b"{}")
    except json.JSONDecodeError:
        d = {}
    name = (d.get("name") or "").strip()
    email = (d.get("email") or "").strip()
    message = (d.get("message") or "").strip()
    if not (name and email and message):
        return JsonResponse({"error": "Name, email and message are required."}, status=400)
    ContactMessage.objects.create(
        name=name, email=email,
        company=(d.get("company") or "").strip(),
        message=message,
    )
    return JsonResponse({"ok": True, "message": "Thank you! We will contact you soon."})