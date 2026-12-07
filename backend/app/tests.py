"""Automated tests covering hours calculation, RBAC, uploads, APIs and CSRF."""
from __future__ import annotations

import json
import shutil
import tempfile
from datetime import timedelta
from decimal import Decimal

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from app.forms import SubmissionForm
from app.models import (
    STATUS_APPROVED,
    STATUS_PENDING,
    STATUS_REJECTED,
    DailyLog,
    StudentProfile,
    Submission,
    User,
)

TEST_MEDIA_ROOT = tempfile.mkdtemp(prefix="ojt-test-media-")


def make_user(username, role, password="TestPass#2026"):
    user = User.objects.create(
        username=username,
        email=f"{username}@example.test",
        first_name=username.capitalize(),
        last_name="Tester",
        role=role,
    )
    user.set_password(password)
    user.save()
    return user


def make_profile(user, advisor, student_number="2022-00001"):
    today = timezone.localdate()
    return StudentProfile.objects.create(
        user=user,
        student_number=student_number,
        program="BS Information Technology",
        company="Acme Corp",
        advisor=advisor,
        required_hours=100,
        start_date=today - timedelta(days=30),
        end_date=today + timedelta(days=60),
    )


class BaseOJTTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.advisor = make_user("advisor_test", User.Role.ADVISOR)
        cls.advisor2 = make_user("advisor_two", User.Role.ADVISOR)
        cls.student_user = make_user("student_test", User.Role.STUDENT)
        cls.other_student_user = make_user("student_other", User.Role.STUDENT)
        cls.profile = make_profile(cls.student_user, cls.advisor, "2022-00001")
        cls.other_profile = make_profile(cls.other_student_user, cls.advisor2, "2022-00002")

    def make_log(self, profile, days_ago=0, status=STATUS_PENDING):
        today = timezone.localdate() - timedelta(days=days_ago)
        clock_in = timezone.now().replace(hour=8, minute=0, second=0, microsecond=0)
        clock_out = clock_in + timedelta(hours=8)
        clock_in = clock_in.replace(year=today.year, month=today.month, day=today.day)
        clock_out = clock_out.replace(year=today.year, month=today.month, day=today.day)
        return DailyLog.objects.create(
            student=profile,
            work_date=today,
            clock_in=clock_in,
            clock_out=clock_out,
            tasks="Implemented responsive dashboard components.",
            status=status,
        )


class HourCalculationTests(BaseOJTTests):
    def test_total_hours_are_computed_from_timestamps(self):
        log = self.make_log(self.profile)
        self.assertEqual(log.hours_rendered, Decimal("8.00"))
        self.assertEqual(self.profile.approved_hours, 0.0)

    def test_only_approved_hours_count_towards_progress(self):
        self.make_log(self.profile, days_ago=2, status=STATUS_APPROVED)
        self.make_log(self.profile, days_ago=1, status=STATUS_PENDING)
        self.make_log(self.profile, days_ago=0, status=STATUS_REJECTED)

        summary = self.profile.hours_by_status()
        self.assertEqual(summary[STATUS_APPROVED], 8.0)
        self.assertEqual(summary[STATUS_PENDING], 8.0)
        self.assertEqual(summary[STATUS_REJECTED], 8.0)
        self.assertEqual(self.profile.progress_percent, 8.0)  # 8 of 100 required

    def test_risk_status_high_when_far_behind_target(self):
        # 30 days into a 90-day, 100-hour placement -> ~33 expected hours.
        self.assertEqual(self.profile.risk_status(), "high")


class RBACMiddlewareTests(BaseOJTTests):
    def test_anonymous_student_page_redirects_to_login(self):
        response = self.client.get(reverse("student_dashboard"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login/", response["Location"])

    def test_anonymous_api_redirects_to_login(self):
        response = self.client.get(reverse("student_dashboard_api"))
        self.assertEqual(response.status_code, 302)

    def test_student_cannot_access_advisor_namespace(self):
        self.client.force_login(self.student_user)
        response = self.client.get(reverse("advisor_dashboard"))
        self.assertEqual(response.status_code, 403)

    def test_advisor_cannot_access_student_namespace(self):
        self.client.force_login(self.advisor)
        response = self.client.get(reverse("student_dashboard"))
        self.assertEqual(response.status_code, 403)

    def test_correct_roles_can_access_their_dashboards(self):
        self.client.force_login(self.student_user)
        self.assertEqual(self.client.get(reverse("student_dashboard")).status_code, 200)
        self.client.force_login(self.advisor)
        self.assertEqual(self.client.get(reverse("advisor_dashboard")).status_code, 200)


@override_settings(MEDIA_ROOT=TEST_MEDIA_ROOT)
class UploadValidationTests(BaseOJTTests):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEST_MEDIA_ROOT, ignore_errors=True)

    def _form(self, uploaded):
        return SubmissionForm(
            data={"kind": Submission.Kind.WEEKLY, "week_number": "1",
                  "title": "Week 1 report"},
            files={"file": uploaded},
            student=self.profile,
        )

    def test_valid_pdf_is_accepted_and_metadata_saved(self):
        pdf = SimpleUploadedFile(
            "week-1.pdf",
            b"%PDF-1.4\n1 0 obj <<>> endobj\ntrailer <<>>\n%%EOF\n",
            content_type="application/pdf",
        )
        form = self._form(pdf)
        self.assertTrue(form.is_valid(), form.errors)
        submission = form.save(commit=False)
        submission.student = self.profile
        submission.save()
        self.assertEqual(submission.mime_type, "application/pdf")
        self.assertGreater(submission.file_size, 0)
        self.assertTrue(submission.file.name.endswith(".pdf"))

    def test_non_pdf_disguised_as_pdf_is_rejected(self):
        evil = SimpleUploadedFile(
            "evil.pdf", b"<html><script>alert(1)</script></html>",
            content_type="application/pdf",
        )
        form = self._form(evil)
        self.assertFalse(form.is_valid())
        self.assertIn("file", form.errors)

    def test_wrong_extension_is_rejected(self):
        exe = SimpleUploadedFile("report.exe", b"%PDF-1.4 fake", content_type="application/pdf")
        form = self._form(exe)
        self.assertFalse(form.is_valid())
        self.assertIn("file", form.errors)

    def test_oversized_file_is_rejected(self):
        oversized = SimpleUploadedFile(
            "big.pdf", b"%PDF-1.4\n" + b"0" * (5 * 1024 * 1024 + 10),
            content_type="application/pdf",
        )
        form = self._form(oversized)
        self.assertFalse(form.is_valid())
        self.assertIn("file", form.errors)


class APITests(BaseOJTTests):
    def test_student_dashboard_api_returns_progress(self):
        self.make_log(self.profile, days_ago=1, status=STATUS_APPROVED)
        self.client.force_login(self.student_user)
        response = self.client.get(reverse("student_dashboard_api"))
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["progress"]["required"], 100)
        self.assertEqual(payload["progress"]["approved"], 8.0)

    def test_advisor_students_api_filters_by_risk(self):
        self.client.force_login(self.advisor)
        response = self.client.get(reverse("advisor_students_api"), {"risk": "high"})
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        numbers = [row["student_number"] for row in payload["students"]]
        self.assertIn("2022-00001", numbers)
        self.assertNotIn("2022-00002", numbers)  # belongs to another advisor

    def test_advisor_can_approve_log(self):
        log = self.make_log(self.profile)
        self.client.force_login(self.advisor)
        response = self.client.post(
            reverse("advisor_log_review_api", args=[log.pk]),
            data=json.dumps({"action": "approve", "remarks": "Verified."}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        log.refresh_from_db()
        self.assertEqual(log.status, STATUS_APPROVED)
        self.assertEqual(log.reviewed_by, self.advisor)

    def test_reject_requires_remarks(self):
        log = self.make_log(self.profile)
        self.client.force_login(self.advisor)
        response = self.client.post(
            reverse("advisor_log_review_api", args=[log.pk]),
            data=json.dumps({"action": "reject", "remarks": ""}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        log.refresh_from_db()
        self.assertEqual(log.status, STATUS_PENDING)

    def test_advisor_cannot_review_other_advisors_student(self):
        log = self.make_log(self.other_profile)
        self.client.force_login(self.advisor)
        response = self.client.post(
            reverse("advisor_log_review_api", args=[log.pk]),
            data=json.dumps({"action": "approve", "remarks": "ok"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 404)

    def test_student_cannot_delete_reviewed_log(self):
        log = self.make_log(self.profile, status=STATUS_APPROVED)
        self.client.force_login(self.student_user)
        response = self.client.delete(reverse("student_log_delete_api", args=[log.pk]))
        self.assertEqual(response.status_code, 409)
        self.assertTrue(DailyLog.objects.filter(pk=log.pk).exists())

    def test_submission_detail_is_scoped_to_owner(self):
        self.client.force_login(self.student_user)
        today = timezone.localdate()
        submission = Submission.objects.create(
            student=self.profile,
            kind=Submission.Kind.WEEKLY,
            week_number=1,
            title="Own report",
        )
        # Detail endpoint requires no stored file, only metadata.
        own = self.client.get(reverse("submission_detail_api", args=[submission.pk]))
        self.assertEqual(own.status_code, 200)

        self.client.force_login(self.other_student_user)
        other = self.client.get(reverse("submission_detail_api", args=[submission.pk]))
        self.assertEqual(other.status_code, 403)


class SecurityTests(BaseOJTTests):
    def test_tasks_are_html_escaped_on_logs_page(self):
        self.make_log(self.profile)
        DailyLog.objects.filter(student=self.profile).update(
            tasks='<script>alert("xss")</script>'
        )
        self.client.force_login(self.student_user)
        response = self.client.get(reverse("student_logs"))
        content = response.content.decode()
        self.assertIn("&lt;script&gt;", content)
        self.assertNotIn('<script>alert("xss")</script>', content)

    def test_post_without_csrf_token_is_rejected(self):
        log = self.make_log(self.profile)
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.advisor)
        response = client.post(
            reverse("advisor_log_review_api", args=[log.pk]),
            data=json.dumps({"action": "approve", "remarks": "ok"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 403)

    def test_post_with_csrf_token_succeeds(self):
        log = self.make_log(self.profile)
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.advisor)
        client.get(reverse("advisor_dashboard"))  # renders csrf token cookie
        token = client.cookies["csrftoken"].value
        response = client.post(
            reverse("advisor_log_review_api", args=[log.pk]),
            data=json.dumps({"action": "approve", "remarks": "ok"}),
            content_type="application/json",
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(response.status_code, 200)
