"""Views for the OJT Manager.

Layering:
  * views.py  -> controllers (request handling, authorisation, JSON APIs)
  * forms.py  -> request-body validation
  * models.py -> persistence + business rules (hour calculation, risk, 3NF)
"""
from __future__ import annotations

import json
from datetime import timedelta
from decimal import Decimal
from functools import wraps

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import (
    Count,
    DecimalField,
    OuterRef,
    Q,
    Subquery,
    Sum,
    Value,
)
from django.db.models.functions import Coalesce, TruncWeek
from django.http import (
    FileResponse,
    Http404,
    HttpResponseForbidden,
    JsonResponse,
)
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_GET, require_POST, require_http_methods

from .forms import (
    DailyLogForm,
    GradeSubmissionForm,
    ReviewLogForm,
    StyledAuthenticationForm,
    StudentRegistrationForm,
    SubmissionForm,
)
from .models import (
    STATUS_APPROVED,
    STATUS_PENDING,
    STATUS_REJECTED,
    DailyLog,
    StudentProfile,
    Submission,
    User,
    compute_risk,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _wants_json(request) -> bool:
    accept = request.headers.get("Accept", "")
    return (
        "application/json" in accept
        or request.headers.get("X-Requested-With") == "XMLHttpRequest"
        or request.content_type == "application/json"
    )


def _json_error(message: str, status: int = 400, **extra) -> JsonResponse:
    payload = {"ok": False, "error": message}
    payload.update(extra)
    return JsonResponse(payload, status=status)


def _forbidden(request, message="You do not have permission to perform this action."):
    if _wants_json(request):
        return _json_error(message, status=403)
    html = render(request, "errors/403.html", status=403)
    return HttpResponseForbidden(html.content)


def _parse_payload(request) -> dict | None:
    if request.content_type and "application/json" in request.content_type:
        try:
            return json.loads(request.body.decode("utf-8") or "{}")
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None
    return request.POST.dict()


def _role_required(role: str):
    """Defence-in-depth decorator (middleware already enforces namespaces)."""

    def decorator(view):
        @wraps(view)
        @login_required
        def wrapped(request, *args, **kwargs):
            user = request.user
            if user.is_superuser or getattr(user, "role", None) == "ADMIN":
                return view(request, *args, **kwargs)
            if getattr(user, "role", None) != role:
                return _forbidden(request)
            return view(request, *args, **kwargs)

        return wrapped

    return decorator


def student_required(view):
    return _role_required("STUDENT")(view)


def advisor_required(view):
    return _role_required("ADVISOR")(view)


def _get_profile(request) -> StudentProfile:
    try:
        return request.user.student_profile
    except StudentProfile.DoesNotExist as exc:
        raise Http404("Student profile not found.") from exc


def _serialize_log(log: DailyLog) -> dict:
    return {
        "id": log.pk,
        "work_date": log.work_date.isoformat(),
        "clock_in": timezone.localtime(log.clock_in).strftime("%Y-%m-%d %H:%M"),
        "clock_out": timezone.localtime(log.clock_out).strftime("%Y-%m-%d %H:%M"),
        "hours": float(log.hours_rendered),
        "status": log.status,
        "status_label": log.get_status_display(),
        "tasks": log.tasks,
        "remarks": log.remarks,
        "reviewed_by": log.reviewed_by.full_name if log.reviewed_by else None,
        "reviewed_at": timezone.localtime(log.reviewed_at).strftime("%Y-%m-%d %H:%M")
        if log.reviewed_at
        else None,
        "can_delete": log.status == STATUS_PENDING,
    }


def _serialize_submission(sub: Submission) -> dict:
    return {
        "id": sub.pk,
        "kind": sub.kind,
        "kind_label": sub.get_kind_display(),
        "week_number": sub.week_number,
        "title": sub.title,
        "status": sub.status,
        "status_label": sub.get_status_display(),
        "score": float(sub.score) if sub.score is not None else None,
        "feedback": sub.feedback,
        "file_size": sub.file_size,
        "file_size_display": sub.file_size_display,
        "submitted_at": timezone.localtime(sub.submitted_at).strftime("%Y-%m-%d %H:%M"),
        "reviewed_by": sub.reviewed_by.full_name if sub.reviewed_by else None,
        "reviewed_at": timezone.localtime(sub.reviewed_at).strftime("%Y-%m-%d %H:%M")
        if sub.reviewed_at
        else None,
        "download_url": sub.get_download_url(),
        "can_review": sub.status == STATUS_PENDING,
        "can_delete": sub.status == STATUS_PENDING,
        "student_number": sub.student.student_number,
        "student_name": sub.student.user.full_name,
    }


def _advisee_queryset(advisor):
    """Annotate every advisee with aggregated hours/counts via subqueries.

    Using correlated subqueries avoids the multiplicative row-inflation that a
    naive double ``JOIN`` (logs x submissions) would introduce into ``SUM``.
    """
    approved_sq = (
        DailyLog.objects.filter(student=OuterRef("pk"), status=STATUS_APPROVED)
        .values("student")
        .annotate(total=Sum("hours_rendered"))
        .values("total")
    )
    pending_hours_sq = (
        DailyLog.objects.filter(student=OuterRef("pk"), status=STATUS_PENDING)
        .values("student")
        .annotate(total=Sum("hours_rendered"))
        .values("total")
    )
    pending_sq = (
        DailyLog.objects.filter(student=OuterRef("pk"), status=STATUS_PENDING)
        .values("student")
        .annotate(c=Count("pk"))
        .values("c")
    )
    rejected_sub_sq = (
        Submission.objects.filter(student=OuterRef("pk"), status=STATUS_REJECTED)
        .values("student")
        .annotate(c=Count("pk"))
        .values("c")
    )
    return (
        StudentProfile.objects.filter(advisor=advisor)
        .select_related("user")
        .annotate(
            approved_total=Coalesce(
                Subquery(approved_sq, output_field=DecimalField(max_digits=9, decimal_places=2)),
                Value(Decimal("0")),
            ),
            pending_total=Coalesce(
                Subquery(
                    pending_hours_sq,
                    output_field=DecimalField(max_digits=9, decimal_places=2),
                ),
                Value(Decimal("0")),
            ),
            pending_count=Coalesce(Subquery(pending_sq), Value(0)),
            rejected_sub_count=Coalesce(Subquery(rejected_sub_sq), Value(0)),
        )
    )


# ---------------------------------------------------------------------------
# Public / auth
# ---------------------------------------------------------------------------
def home(request):
    if request.user.is_authenticated:
        return redirect(_dashboard_url(request.user))
    return render(request, "home.html")


def _dashboard_url(user) -> str:
    role = getattr(user, "role", "")
    if user.is_superuser or role == "ADMIN":
        return "/django-admin/"
    if role == "ADVISOR":
        return reverse("advisor_dashboard")
    if role == "STUDENT":
        return reverse("student_dashboard")
    return reverse("login")


def login_view(request):
    if request.user.is_authenticated:
        return redirect(_dashboard_url(request.user))
    next_url = request.GET.get("next") or request.POST.get("next") or ""
    if request.method == "POST":
        form = StyledAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data["username"],
                password=form.cleaned_data["password"],
            )
            if user is not None and user.is_active:
                login(request, user)
                if next_url and url_has_allowed_host_and_scheme(
                    next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
                ):
                    return redirect(next_url)
                return redirect(_dashboard_url(user))
        messages.error(request, "Invalid username or password.")
    else:
        form = StyledAuthenticationForm(request)
    form.fields["username"].widget.attrs["value"] = request.POST.get("username", "")
    return render(request, "auth/login.html", {"form": form, "next": next_url})


def register_view(request):
    if request.user.is_authenticated:
        return redirect(_dashboard_url(request.user))
    if request.method == "POST":
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created. Welcome to OJT Manager!")
            return redirect("student_dashboard")
        messages.error(request, "Please correct the highlighted fields.")
    else:
        form = StudentRegistrationForm()
    return render(request, "auth/register.html", {"form": form})


@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, "You have been signed out.")
    return redirect("login")


def health(request):
    return JsonResponse({"status": "ok", "service": "ojt-manager"})


# ---------------------------------------------------------------------------
# Student views
# ---------------------------------------------------------------------------
@student_required
@require_GET
def student_dashboard(request):
    profile = _get_profile(request)
    logs = list(profile.daily_logs.all()[:5])
    submissions = list(profile.submissions.all()[:5])
    summary = profile.hours_by_status()
    context = {
        "profile": profile,
        "summary": summary,
        "approved_hours": summary[STATUS_APPROVED],
        "pending_hours": summary[STATUS_PENDING],
        "rejected_hours": summary[STATUS_REJECTED],
        "progress_percent": profile.progress_percent,
        "remaining_hours": profile.remaining_hours,
        "expected_hours": profile.expected_hours_to_date(),
        "risk": profile.risk_status(),
        "recent_logs": logs,
        "recent_submissions": submissions,
        "pending_log_count": profile.daily_logs.filter(status=STATUS_PENDING).count(),
        "pending_submission_count": profile.submissions.filter(status=STATUS_PENDING).count(),
    }
    return render(request, "student/dashboard.html", context)


@student_required
@require_http_methods(["GET", "POST"])
def student_logs(request):
    profile = _get_profile(request)
    if request.method == "POST":
        form = DailyLogForm(request.POST, student=profile)
        if form.is_valid():
            log = form.save(commit=False)
            log.student = profile
            log.save()
            messages.success(
                request,
                f"Log saved for {log.work_date}. Rendered {log.hours_rendered} hours.",
            )
            return redirect("student_logs")
        messages.error(request, "Could not save the log. Please check the form.")
    else:
        form = DailyLogForm(student=profile)

    status = request.GET.get("status", "")
    logs = profile.daily_logs.all()
    if status in {STATUS_PENDING, STATUS_APPROVED, STATUS_REJECTED}:
        logs = logs.filter(status=status)
    context = {
        "profile": profile,
        "form": form,
        "logs": logs,
        "status_filter": status,
        "status_choices": [
            ("", "All statuses"),
            (STATUS_PENDING, "Pending"),
            (STATUS_APPROVED, "Approved"),
            (STATUS_REJECTED, "Rejected"),
        ],
    }
    return render(request, "student/logs.html", context)


@student_required
@require_http_methods(["GET", "POST"])
def student_submissions(request):
    profile = _get_profile(request)
    if request.method == "POST":
        form = SubmissionForm(request.POST, request.FILES, student=profile)
        if form.is_valid():
            submission = form.save(commit=False)
            submission.student = profile
            submission.save()
            messages.success(request, "Submission uploaded successfully.")
            return redirect("student_submissions")
        messages.error(request, "Upload failed. Please check the highlighted fields.")
    else:
        form = SubmissionForm(student=profile)

    kind = request.GET.get("kind", "")
    submissions = profile.submissions.all()
    if kind in {Submission.Kind.WEEKLY, Submission.Kind.MILESTONE}:
        submissions = submissions.filter(kind=kind)
    context = {
        "profile": profile,
        "form": form,
        "submissions": submissions,
        "kind_filter": kind,
        "kind_choices": [
            ("", "All submissions"),
            (Submission.Kind.WEEKLY, "Weekly reports"),
            (Submission.Kind.MILESTONE, "Milestones"),
        ],
    }
    return render(request, "student/submissions.html", context)


@student_required
@require_GET
def student_profile(request):
    profile = _get_profile(request)
    return render(request, "student/profile.html", {"profile": profile})


# -- Student JSON APIs ------------------------------------------------------
@student_required
@require_GET
def student_dashboard_api(request):
    profile = _get_profile(request)
    summary = profile.hours_by_status()

    monday = timezone.localdate() - timedelta(days=timezone.localdate().weekday())
    week_starts = [monday - timedelta(weeks=7 - i) for i in range(8)]
    rows = (
        profile.daily_logs.filter(work_date__gte=week_starts[0])
        .annotate(week=TruncWeek("work_date"))
        .values("week", "status")
        .annotate(total=Sum("hours_rendered"))
    )
    bucket: dict[tuple[str, str], float] = {}
    for row in rows:
        week = row["week"]
        if hasattr(week, "date"):
            week = week.date()
        key = (week.isoformat() if hasattr(week, "isoformat") else str(week), row["status"])
        bucket[key] = float(row["total"] or 0)

    labels, approved_series, pending_series = [], [], []
    for start in week_starts:
        key = start.isoformat()
        labels.append(start.strftime("%b %d"))
        approved_series.append(round(bucket.get((key, STATUS_APPROVED), 0), 2))
        pending_series.append(round(bucket.get((key, STATUS_PENDING), 0), 2))

    pending_count = profile.daily_logs.filter(status=STATUS_PENDING).count()
    approved_count = profile.daily_logs.filter(status=STATUS_APPROVED).count()
    rejected_count = profile.daily_logs.filter(status=STATUS_REJECTED).count()

    return JsonResponse(
        {
            "ok": True,
            "student": {
                "student_number": profile.student_number,
                "name": profile.user.full_name,
                "company": profile.company,
                "advisor": profile.advisor.full_name,
            },
            "progress": {
                "required": profile.required_hours,
                "approved": round(summary[STATUS_APPROVED], 2),
                "pending": round(summary[STATUS_PENDING], 2),
                "rejected": round(summary[STATUS_REJECTED], 2),
                "remaining": round(profile.remaining_hours, 2),
                "expected": profile.expected_hours_to_date(),
                "percent": profile.progress_percent,
            },
            "log_counts": {
                "pending": pending_count,
                "approved": approved_count,
                "rejected": rejected_count,
            },
            "weekly": {
                "labels": labels,
                "approved": approved_series,
                "pending": pending_series,
            },
            "risk": profile.risk_status(),
        }
    )


@student_required
@require_GET
def student_logs_api(request):
    profile = _get_profile(request)
    logs = profile.daily_logs.all()
    status = request.GET.get("status", "")
    if status in {STATUS_PENDING, STATUS_APPROVED, STATUS_REJECTED}:
        logs = logs.filter(status=status)
    query = (request.GET.get("q") or "").strip()
    if query:
        logs = logs.filter(Q(tasks__icontains=query) | Q(remarks__icontains=query))
    return JsonResponse({"ok": True, "logs": [_serialize_log(log) for log in logs[:200]]})


@student_required
@require_http_methods(["DELETE", "POST"])
def student_log_delete_api(request, pk: int):
    profile = _get_profile(request)
    log = get_object_or_404(DailyLog, pk=pk, student=profile)
    if log.status != STATUS_PENDING:
        return _json_error("Approved or rejected logs cannot be deleted.", status=409)
    log.delete()
    return JsonResponse({"ok": True, "deleted": pk})


@student_required
@require_http_methods(["DELETE", "POST"])
def student_submission_delete_api(request, pk: int):
    profile = _get_profile(request)
    submission = get_object_or_404(Submission, pk=pk, student=profile)
    if submission.status != STATUS_PENDING:
        return _json_error("Reviewed submissions cannot be deleted.", status=409)
    storage = submission.file.storage
    name = submission.file.name
    submission.delete()
    if name:
        storage.delete(name)
    return JsonResponse({"ok": True, "deleted": pk})


# ---------------------------------------------------------------------------
# Advisor views
# ---------------------------------------------------------------------------
@advisor_required
@require_GET
def advisor_dashboard(request):
    advisees = list(_advisee_queryset(request.user))
    risk_counts = {"low": 0, "medium": 0, "high": 0}
    for student in advisees:
        risk_counts[compute_risk(
            student, float(student.approved_total or 0),
            int(student.pending_count or 0), int(student.rejected_sub_count or 0)
        )] += 1

    pending_logs = DailyLog.objects.filter(
        student__advisor=request.user, status=STATUS_PENDING
    ).select_related("student__user")[:8]
    pending_submissions = Submission.objects.filter(
        student__advisor=request.user, status=STATUS_PENDING
    ).select_related("student__user")[:8]

    context = {
        "advisee_count": len(advisees),
        "risk_counts": risk_counts,
        "pending_logs": pending_logs,
        "pending_submissions": pending_submissions,
        "pending_log_total": DailyLog.objects.filter(
            student__advisor=request.user, status=STATUS_PENDING
        ).count(),
        "pending_submission_total": Submission.objects.filter(
            student__advisor=request.user, status=STATUS_PENDING
        ).count(),
    }
    return render(request, "advisor/dashboard.html", context)


@advisor_required
@require_GET
def advisor_students(request):
    return render(request, "advisor/students.html")


@advisor_required
@require_GET
def advisor_students_api(request):
    query = (request.GET.get("q") or "").strip()
    risk_filter = (request.GET.get("risk") or "").strip().lower()
    program = (request.GET.get("program") or "").strip()

    students = _advisee_queryset(request.user)
    if query:
        students = students.filter(
            Q(student_number__icontains=query)
            | Q(user__first_name__icontains=query)
            | Q(user__last_name__icontains=query)
            | Q(user__username__icontains=query)
            | Q(company__icontains=query)
            | Q(program__icontains=query)
        )
    if program:
        students = students.filter(program=program)

    rows = []
    for student in students:
        risk = compute_risk(
            student,
            float(student.approved_total or 0),
            int(student.pending_count or 0),
            int(student.rejected_sub_count or 0),
        )
        if risk_filter and risk != risk_filter:
            continue
        approved = float(student.approved_total or 0)
        percent = round(min(approved / student.required_hours * 100, 100.0), 2) \
            if student.required_hours else 0.0
        rows.append(
            {
                "id": student.pk,
                "student_number": student.student_number,
                "name": student.user.full_name,
                "program": student.program,
                "company": student.company,
                "approved_hours": round(approved, 2),
                "required_hours": student.required_hours,
                "percent": percent,
                "expected_hours": student.expected_hours_to_date(),
                "pending_logs": int(student.pending_count or 0),
                "risk": risk,
                "risk_label": risk.capitalize(),
            }
        )

    programs = list(
        StudentProfile.objects.filter(advisor=request.user)
        .values_list("program", flat=True)
        .distinct()
        .order_by("program")
    )
    return JsonResponse(
        {
            "ok": True,
            "count": len(rows),
            "students": rows,
            "programs": programs,
        }
    )


@advisor_required
@require_GET
def advisor_logs(request):
    status = request.GET.get("status", STATUS_PENDING)
    student_number = (request.GET.get("student") or "").strip()
    logs = DailyLog.objects.filter(student__advisor=request.user).select_related(
        "student__user", "reviewed_by"
    )
    if status in {STATUS_PENDING, STATUS_APPROVED, STATUS_REJECTED}:
        logs = logs.filter(status=status)
    if student_number:
        logs = logs.filter(student__student_number=student_number)
    context = {
        "logs": logs[:200],
        "status_filter": status,
        "student_filter": student_number,
        "status_choices": [
            (STATUS_PENDING, "Pending"),
            (STATUS_APPROVED, "Approved"),
            (STATUS_REJECTED, "Rejected"),
            ("", "All"),
        ],
    }
    return render(request, "advisor/logs.html", context)


@advisor_required
@require_http_methods(["POST"])
def advisor_log_review_api(request, pk: int):
    payload = _parse_payload(request)
    if payload is None:
        return _json_error("Malformed JSON payload.")
    log = get_object_or_404(
        DailyLog.objects.select_related("student__user"), pk=pk,
        student__advisor=request.user,
    )
    if log.status != STATUS_PENDING:
        return _json_error("This log has already been reviewed.", status=409)

    form = ReviewLogForm(payload)
    if not form.is_valid():
        return _json_error("Invalid review payload.", errors=form.errors.get_json_data())

    action = form.cleaned_data["action"]
    log.status = STATUS_APPROVED if action == "approve" else STATUS_REJECTED
    log.remarks = form.cleaned_data.get("remarks", "")
    log.reviewed_by = request.user
    log.reviewed_at = timezone.now()
    log.save(update_fields=["status", "remarks", "reviewed_by", "reviewed_at", "updated_at"])
    return JsonResponse({"ok": True, "log": _serialize_log(log)})


@advisor_required
@require_GET
def advisor_submissions(request):
    kind = request.GET.get("kind", "")
    status = request.GET.get("status", STATUS_PENDING)
    submissions = Submission.objects.filter(
        student__advisor=request.user
    ).select_related("student__user", "reviewed_by")
    if kind in {Submission.Kind.WEEKLY, Submission.Kind.MILESTONE}:
        submissions = submissions.filter(kind=kind)
    if status in {STATUS_PENDING, STATUS_APPROVED, STATUS_REJECTED}:
        submissions = submissions.filter(status=status)
    context = {
        "submissions": submissions[:200],
        "kind_filter": kind,
        "status_filter": status,
        "kind_choices": [
            ("", "All types"),
            (Submission.Kind.WEEKLY, "Weekly reports"),
            (Submission.Kind.MILESTONE, "Milestones"),
        ],
        "status_choices": [
            (STATUS_PENDING, "Pending"),
            (STATUS_APPROVED, "Approved"),
            (STATUS_REJECTED, "Rejected"),
            ("", "All"),
        ],
    }
    return render(request, "advisor/submissions.html", context)


@advisor_required
@require_POST
def advisor_submission_grade_api(request, pk: int):
    payload = _parse_payload(request)
    if payload is None:
        return _json_error("Malformed JSON payload.")
    submission = get_object_or_404(
        Submission.objects.select_related("student__user"), pk=pk,
        student__advisor=request.user,
    )
    if submission.status != STATUS_PENDING:
        return _json_error("This submission has already been reviewed.", status=409)

    form = GradeSubmissionForm(payload)
    if not form.is_valid():
        return _json_error("Invalid grading payload.", errors=form.errors.get_json_data())

    action = form.cleaned_data["action"]
    submission.status = STATUS_APPROVED if action == "approve" else STATUS_REJECTED
    submission.score = form.cleaned_data.get("score")
    submission.feedback = form.cleaned_data.get("feedback", "")
    submission.reviewed_by = request.user
    submission.reviewed_at = timezone.now()
    submission.save(
        update_fields=["status", "score", "feedback", "reviewed_by", "reviewed_at"]
    )
    return JsonResponse({"ok": True, "submission": _serialize_submission(submission)})


@advisor_required
@require_GET
def advisor_dashboard_api(request):
    students = list(_advisee_queryset(request.user))
    labels, approved_hours, pending_hours = [], [], []
    risk_counts = {"low": 0, "medium": 0, "high": 0}

    for student in students:
        approved = float(student.approved_total or 0)
        risk = compute_risk(
            student, approved, int(student.pending_count or 0),
            int(student.rejected_sub_count or 0),
        )
        risk_counts[risk] += 1
        labels.append(f"{student.student_number}")
        approved_hours.append(round(approved, 2))
        pending_hours.append(round(float(student.pending_total or 0), 2))

    return JsonResponse(
        {
            "ok": True,
            "students": {
                "labels": labels,
                "approved": approved_hours,
                "pending": pending_hours,
                "required": students[0].required_hours if students else 0,
            },
            "risk": risk_counts,
            "totals": {
                "advisees": len(students),
                "pending_logs": DailyLog.objects.filter(
                    student__advisor=request.user, status=STATUS_PENDING
                ).count(),
                "pending_submissions": Submission.objects.filter(
                    student__advisor=request.user, status=STATUS_PENDING
                ).count(),
            },
        }
    )


# ---------------------------------------------------------------------------
# Shared: submission detail modal + protected download
# ---------------------------------------------------------------------------
def _submission_accessible(request, submission: Submission) -> bool:
    user = request.user
    if user.is_superuser or getattr(user, "role", None) == "ADMIN":
        return True
    if getattr(user, "role", None) == "STUDENT":
        profile = getattr(user, "student_profile", None)
        return profile is not None and submission.student_id == profile.pk
    if getattr(user, "role", None) == "ADVISOR":
        return submission.student.advisor_id == user.pk
    return False


@login_required
@require_GET
def submission_detail_api(request, pk: int):
    submission = get_object_or_404(
        Submission.objects.select_related("student__user", "reviewed_by"), pk=pk
    )
    if not _submission_accessible(request, submission):
        return _json_error("You do not have permission to view this submission.", status=403)
    return JsonResponse({"ok": True, "submission": _serialize_submission(submission)})


@login_required
@require_GET
def submission_download(request, pk: int):
    submission = get_object_or_404(Submission, pk=pk)
    if not _submission_accessible(request, submission):
        return _forbidden(request, "You do not have permission to download this file.")
    try:
        file_handle = submission.file.open("rb")
    except (FileNotFoundError, OSError, ValueError):
        raise Http404("The stored file could not be found.")
    response = FileResponse(
        file_handle,
        as_attachment=False,
        filename=f"OJT-{submission.student.student_number}-{submission.title[:40]}.pdf",
        content_type="application/pdf",
    )
    response["X-Content-Type-Options"] = "nosniff"
    response["Content-Security-Policy"] = "default-src 'none'; object-src 'none'"
    return response
