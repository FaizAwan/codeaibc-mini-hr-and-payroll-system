"""Role and tenant checks used by every API view."""
from functools import wraps

from django.http import JsonResponse


def json_login_required(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse({"error": "Please log in."}, status=401)
        return view(request, *args, **kwargs)
    return wrapper


def roles_required(*allowed):
    """Only the listed roles may call the view."""
    def decorator(view):
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return JsonResponse({"error": "Please log in."}, status=401)
            if request.user.role not in allowed:
                return JsonResponse({"error": "You do not have permission for this action."}, status=403)
            return view(request, *args, **kwargs)
        return wrapper
    return decorator


def super_admin_required(view):
    return roles_required("super_admin")(view)


def tenant_of(request):
    """Return the logged-in user's tenant. Every query filters by this."""
    return request.user.tenant