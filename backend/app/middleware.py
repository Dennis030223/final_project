"""Custom Role-Based Access Control middleware.

The middleware enforces coarse-grained RBAC at the URL-namespace level so a
new view cannot accidentally forget its role guard:

* ``/student/...`` -> Student Trainee only
* ``/advisor/...`` -> Faculty Advisor / Industry Mentor only
* ``/manage/...``  -> Administrator only

Unauthenticated requests are redirected to the login page (preserving the
``next`` target). Authenticated users hitting a namespace that does not match
their role receive an HTTP 403 Forbidden response.
"""
from __future__ import annotations

from urllib.parse import urlencode

from django.conf import settings
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import redirect
from django.template.loader import render_to_string

ROLE_STUDENT = "STUDENT"
ROLE_ADVISOR = "ADVISOR"
ROLE_ADMIN = "ADMIN"

# Prefix -> set of roles allowed to access it.
ROLE_PREFIXES: dict[str, set[str]] = {
    "/student/": {ROLE_STUDENT},
    "/advisor/": {ROLE_ADVISOR},
    "/manage/": {ROLE_ADMIN},
}

PUBLIC_PREFIXES = (
    "/static/",
    "/media/",
    "/django-admin/",
    "/login/",
    "/logout/",
    "/register/",
    "/favicon.ico",
)


def _wants_json(request) -> bool:
    accept = request.headers.get("Accept", "")
    return (
        "application/json" in accept
        or request.headers.get("X-Requested-With") == "XMLHttpRequest"
        or request.headers.get("Sec-Fetch-Dest") == "empty"
    )


class RBACMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path_info
        allowed_roles = self._match_roles(path)
        if allowed_roles is None:
            return self.get_response(request)

        user = getattr(request, "user", None)
        if user is None or not user.is_authenticated:
            query = urlencode({"next": request.get_full_path()})
            return redirect(f"{settings.LOGIN_URL}?{query}")

        role = getattr(user, "role", "")
        if user.is_superuser or role == ROLE_ADMIN:
            return self.get_response(request)

        if role not in allowed_roles:
            return self._forbidden(request, required=sorted(allowed_roles))

        return self.get_response(request)

    @staticmethod
    def _match_roles(path: str) -> set[str] | None:
        for prefix in PUBLIC_PREFIXES:
            if path.startswith(prefix):
                return None
        for prefix, roles in ROLE_PREFIXES.items():
            if path.startswith(prefix):
                return roles
        return None

    @staticmethod
    def _forbidden(request, required: list[str]) -> HttpResponseForbidden:
        if _wants_json(request):
            return JsonResponse(
                {
                    "ok": False,
                    "error": "forbidden",
                    "detail": "You do not have permission to perform this action.",
                },
                status=403,
            )
        html = render_to_string(
            "errors/403.html",
            {"required_roles": required, "requested_path": request.path},
            request=request,
        )
        return HttpResponseForbidden(html)
