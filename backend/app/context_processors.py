"""Template context shared by every page."""


def ojt_context(request):
    user = getattr(request, "user", None)
    role = ""
    if user is not None and user.is_authenticated:
        role = getattr(user, "role", "")
        if user.is_superuser:
            role = "ADMIN"
    return {
        "current_role": role,
        "is_student": role == "STUDENT",
        "is_advisor": role == "ADVISOR",
        "is_admin_role": role == "ADMIN",
        "app_name": "OJT Manager",
    }
