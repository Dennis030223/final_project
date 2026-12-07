"""Forms provide the server-side half of the dual-layer validation strategy."""
from __future__ import annotations

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.core.exceptions import ValidationError
from django.utils import timezone

from .models import (
    STATUS_APPROVED,
    STATUS_REJECTED,
    DailyLog,
    StudentProfile,
    Submission,
    User,
)
from .validators import validate_pdf_upload

BASE_INPUT = "form-control"
BASE_SELECT = "form-select"


class BootstrapMixin:
    """Apply Bootstrap 5 classes to every rendered widget."""

    def _bootstrapify(self):
        for name, field in self.fields.items():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                css = "form-check-input"
            elif isinstance(widget, (forms.Select, forms.SelectMultiple)):
                css = BASE_SELECT
            else:
                css = BASE_INPUT
            existing = widget.attrs.get("class", "")
            widget.attrs["class"] = f"{existing} {css}".strip()


class StyledAuthenticationForm(BootstrapMixin, AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update(
            {"placeholder": "Username", "autofocus": True, "autocomplete": "username"}
        )
        self.fields["password"].widget.attrs.update(
            {"placeholder": "Password", "autocomplete": "current-password"}
        )
        self._bootstrapify()


class StudentRegistrationForm(BootstrapMixin, UserCreationForm):
    first_name = forms.CharField(max_length=150, required=True)
    last_name = forms.CharField(max_length=150, required=True)
    email = forms.EmailField(required=True)
    student_number = forms.CharField(max_length=20, label="Student number")
    program = forms.CharField(max_length=120)
    company = forms.CharField(max_length=150, label="Company / Industry partner")
    industry_mentor = forms.CharField(
        max_length=120, required=False, label="Industry mentor (optional)"
    )
    advisor = forms.ModelChoiceField(
        queryset=User.objects.none(), label="Faculty advisor"
    )
    required_hours = forms.IntegerField(
        min_value=1, max_value=2000, initial=486, label="Required OJT hours"
    )
    start_date = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))
    end_date = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["advisor"].queryset = User.objects.filter(
            role=User.Role.ADVISOR, is_active=True
        ).order_by("first_name", "last_name", "username")
        self.fields["username"].widget.attrs.update({"autocomplete": "username"})
        self.fields["email"].widget.attrs.update({"autocomplete": "email"})
        self.fields["password1"].widget.attrs.update({"autocomplete": "new-password"})
        self.fields["password2"].widget.attrs.update({"autocomplete": "new-password"})
        self.fields["start_date"].initial = timezone.localdate()
        self._bootstrapify()

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError("An account with this email already exists.")
        return email

    def clean_student_number(self):
        number = self.cleaned_data["student_number"].strip().upper()
        if StudentProfile.objects.filter(student_number=number).exists():
            raise ValidationError("This student number is already registered.")
        return number

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get("start_date")
        end = cleaned.get("end_date")
        if start and end and end <= start:
            self.add_error("end_date", "End date must be after the start date.")
        return cleaned

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        user.role = User.Role.STUDENT
        if commit:
            user.save()
            StudentProfile.objects.create(
                user=user,
                student_number=self.cleaned_data["student_number"],
                program=self.cleaned_data["program"],
                company=self.cleaned_data["company"],
                industry_mentor=self.cleaned_data.get("industry_mentor", ""),
                advisor=self.cleaned_data["advisor"],
                required_hours=self.cleaned_data["required_hours"],
                start_date=self.cleaned_data["start_date"],
                end_date=self.cleaned_data["end_date"],
            )
        return user


class DailyLogForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = DailyLog
        fields = ("work_date", "clock_in", "clock_out", "tasks")
        widgets = {
            "work_date": forms.DateInput(attrs={"type": "date"}),
            "clock_in": forms.DateTimeInput(
                attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"
            ),
            "clock_out": forms.DateTimeInput(
                attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"
            ),
            "tasks": forms.Textarea(attrs={"rows": 3, "maxlength": 2000,
                                           "placeholder": "Describe the tasks you rendered today..."}),
        }

    def __init__(self, *args, student: StudentProfile | None = None, **kwargs):
        super().__init__(*args, **kwargs)
        self.student = student
        if student is not None:
            self.instance.student = student
        for name in ("clock_in", "clock_out"):
            self.fields[name].input_formats = [
                "%Y-%m-%dT%H:%M",
                "%Y-%m-%dT%H:%M:%S",
                "%Y-%m-%d %H:%M",
                "%Y-%m-%d %H:%M:%S",
            ]
        if student is not None:
            self.fields["work_date"].widget.attrs.update(
                {"min": student.start_date.isoformat(), "max": student.end_date.isoformat()}
            )
        self.fields["work_date"].initial = timezone.localdate()
        self.fields["tasks"].widget.attrs.update({"minlength": 10})
        self._bootstrapify()

    def clean_work_date(self):
        work_date = self.cleaned_data["work_date"]
        if self.student and not (self.student.start_date <= work_date <= self.student.end_date):
            raise ValidationError("Work date must fall inside the OJT placement period.")
        return work_date

    def clean(self):
        cleaned = super().clean()
        clock_in = cleaned.get("clock_in")
        clock_out = cleaned.get("clock_out")
        if clock_in and clock_out:
            if clock_out <= clock_in:
                self.add_error("clock_out", "Clock-out must be later than clock-in.")
            else:
                hours = (clock_out - clock_in).total_seconds() / 3600
                if hours > 16:
                    self.add_error("clock_out", "A single log may not exceed 16 hours.")
        work_date = cleaned.get("work_date")
        if self.student and work_date:
            duplicate = DailyLog.objects.filter(
                student=self.student, work_date=work_date
            )
            if self.instance.pk:
                duplicate = duplicate.exclude(pk=self.instance.pk)
            if duplicate.exists():
                self.add_error("work_date", "A log for this date already exists.")
        return cleaned


class SubmissionForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Submission
        fields = ("kind", "week_number", "title", "file")
        widgets = {
            "file": forms.ClearableFileInput(attrs={"accept": "application/pdf,.pdf"}),
            "title": forms.TextInput(attrs={"maxlength": 150}),
        }

    def __init__(self, *args, student: StudentProfile | None = None, **kwargs):
        super().__init__(*args, **kwargs)
        self.student = student
        self.fields["file"].required = True
        self.fields["week_number"].required = False
        if student is not None:
            last = (
                student.submissions.filter(kind=Submission.Kind.WEEKLY)
                .order_by("-week_number")
                .values_list("week_number", flat=True)
                .first()
            )
            if last:
                self.fields["week_number"].initial = last + 1
        self._bootstrapify()

    def clean(self):
        cleaned = super().clean()
        kind = cleaned.get("kind")
        week_number = cleaned.get("week_number")

        if kind == Submission.Kind.WEEKLY:
            if not week_number:
                self.add_error("week_number", "Week number is required for weekly reports.")
            elif week_number > 52:
                self.add_error("week_number", "Week number must be 52 or below.")
        else:
            cleaned["week_number"] = None
            self.instance.week_number = None

        if self.student and kind == Submission.Kind.WEEKLY and week_number:
            duplicate = Submission.objects.filter(
                student=self.student, kind=kind, week_number=week_number
            )
            if self.instance.pk:
                duplicate = duplicate.exclude(pk=self.instance.pk)
            if duplicate.exists():
                self.add_error("week_number", "A report for this week was already submitted.")
        return cleaned

    def clean_file(self):
        uploaded = self.cleaned_data.get("file")
        validate_pdf_upload(uploaded)
        return uploaded


class ReviewLogForm(forms.Form):
    action = forms.ChoiceField(choices=[("approve", "Approve"), ("reject", "Reject")])
    remarks = forms.CharField(required=False, max_length=1000)

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("action") == "reject" and not (cleaned.get("remarks") or "").strip():
            raise ValidationError("Remarks are required when rejecting a log.")
        return cleaned


class GradeSubmissionForm(forms.Form):
    action = forms.ChoiceField(choices=[("approve", "Approve"), ("reject", "Reject")])
    score = forms.DecimalField(
        required=False, min_value=0, max_value=100, max_digits=5, decimal_places=2
    )
    feedback = forms.CharField(required=False, max_length=2000)

    def clean(self):
        cleaned = super().clean()
        action = cleaned.get("action")
        if action == "approve" and cleaned.get("score") is None:
            raise ValidationError("A score (0-100) is required when approving a submission.")
        if action == "reject" and not (cleaned.get("feedback") or "").strip():
            raise ValidationError("Feedback is required when rejecting a submission.")
        return cleaned
