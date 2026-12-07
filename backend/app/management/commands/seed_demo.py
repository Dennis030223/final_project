"""Seed demo data for the OJT Manager.

Creates:
  * 1 administrator, 2 advisors, 4 student trainees
  * placement profiles with advisors and required hours
  * daily logs across the last ~6 weeks (approved / pending / rejected)
  * weekly PDF reports and capstone milestones with real PDF files

Usage:
    python manage.py seed_demo            # idempotent upsert
    python manage.py seed_demo --fresh    # wipe app data first
"""
from __future__ import annotations

from datetime import date, datetime, time, timedelta
from io import BytesIO

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from app.models import (
    STATUS_APPROVED,
    STATUS_PENDING,
    STATUS_REJECTED,
    DailyLog,
    StudentProfile,
    Submission,
    User,
)

ADMIN_PASSWORD = "Admin#2026"
ADVISOR_PASSWORD = "Advisor#2026"
STUDENT_PASSWORD = "Student#2026"

TASKS = [
    "Migrated UI wireframes into responsive Bootstrap components.",
    "Reviewed pull requests and documented QA findings for the sprint.",
    "Tested API endpoints with Postman and logged defect tickets.",
    "Assisted the data team in cleaning weekly operational reports.",
    "Implemented client-side form validation and accessibility fixes.",
    "Participated in daily stand-up and updated the task board.",
    "Prepared database backup and verified restore procedures.",
    "Drafted technical documentation for the onboarding module.",
]


def build_pdf(title: str, lines: list[str]) -> bytes:
    """Create a tiny but structurally valid single-page PDF in memory."""
    def escape(text: str) -> str:
        return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    content_lines = ["BT", "/F1 18 Tf", "72 720 Td", f"({escape(title)}) Tj", "/F1 11 Tf"]
    for line in lines:
        content_lines += ["0 -20 Td", f"({escape(line)}) Tj"]
    content_lines.append("ET")
    stream = "\n".join(content_lines).encode("latin-1", "replace")

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        b"/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]

    buffer = BytesIO()
    buffer.write(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for index, body in enumerate(objects, start=1):
        offsets.append(buffer.tell())
        buffer.write(f"{index} 0 obj\n".encode("latin-1"))
        buffer.write(body)
        buffer.write(b"\nendobj\n")

    xref_offset = buffer.tell()
    buffer.write(f"xref\n0 {len(objects) + 1}\n".encode("latin-1"))
    buffer.write(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        buffer.write(f"{offset:010d} 00000 n \n".encode("latin-1"))
    buffer.write(
        b"trailer\n<< /Size "
        + str(len(objects) + 1).encode()
        + b" /Root 1 0 R >>\nstartxref\n"
        + str(xref_offset).encode()
        + b"\n%%EOF\n"
    )
    return buffer.getvalue()


class Command(BaseCommand):
    help = "Seed the OJT Manager database with demo users, logs and submissions."

    def add_arguments(self, parser):
        parser.add_argument(
            "--fresh",
            action="store_true",
            help="Delete all existing app users/logs/submissions before seeding.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options["fresh"]:
            self.stdout.write("Wiping existing OJT data...")
            Submission.objects.all().delete()
            DailyLog.objects.all().delete()
            StudentProfile.objects.all().delete()
            User.objects.all().delete()

        admin = self._make_user(
            username="admin",
            email="admin@ojt.local",
            first="System",
            last="Administrator",
            role=User.Role.ADMIN,
            password=ADMIN_PASSWORD,
            is_staff=True,
            is_superuser=True,
        )

        advisors = [
            self._make_user("advisor1", "advisor1@ojt.local", "Maria", "Santos",
                            User.Role.ADVISOR, ADVISOR_PASSWORD),
            self._make_user("advisor2", "advisor2@ojt.local", "Ramon", "Cruz",
                            User.Role.ADVISOR, ADVISOR_PASSWORD),
        ]

        today = timezone.localdate()
        students_spec = [
            {
                "username": "student1",
                "email": "student1@ojt.local",
                "first": "Joshua",
                "last": "Cantorna",
                "student_number": "2022-00123",
                "program": "BS Information Technology",
                "company": "Northwind Digital Solutions",
                "mentor": "Engr. Liza Fernandez",
                "advisor": advisors[0],
                "start": today - timedelta(days=70),
                "weeks": 5,
            },
            {
                "username": "student2",
                "email": "student2@ojt.local",
                "first": "Andrea",
                "last": "Reyes",
                "student_number": "2022-00124",
                "program": "BS Computer Science",
                "company": "Bluewave Analytics",
                "mentor": "Mr. Paolo Lim",
                "advisor": advisors[0],
                "start": today - timedelta(days=70),
                "weeks": 4,
            },
            {
                "username": "student3",
                "email": "student3@ojt.local",
                "first": "Miguel",
                "last": "Torres",
                "student_number": "2022-00125",
                "program": "BS Information Systems",
                "company": "Summit Health Systems",
                "mentor": "Ms. Grace Uy",
                "advisor": advisors[1],
                "start": today - timedelta(days=56),
                "weeks": 2,
            },
            {
                "username": "student4",
                "email": "student4@ojt.local",
                "first": "Bea",
                "last": "Navarro",
                "student_number": "2022-00126",
                "program": "BS Information Technology",
                "company": "PixelForge Studios",
                "mentor": "Mr. Aldrin Go",
                "advisor": advisors[1],
                "start": today - timedelta(days=42),
                "weeks": 2,
            },
        ]

        profiles = []
        weeks_by_username = {}
        for spec in students_spec:
            user = self._make_user(
                spec["username"], spec["email"], spec["first"], spec["last"],
                User.Role.STUDENT, STUDENT_PASSWORD,
            )
            start = spec["start"]
            profile, _ = StudentProfile.objects.update_or_create(
                user=user,
                defaults={
                    "student_number": spec["student_number"],
                    "program": spec["program"],
                    "company": spec["company"],
                    "industry_mentor": spec["mentor"],
                    "advisor": spec["advisor"],
                    "required_hours": 486,
                    "start_date": start,
                    "end_date": start + timedelta(days=180),
                },
            )
            profiles.append(profile)
            weeks_by_username[profile.user.username] = spec["weeks"]

        log_count = 0
        for profile in profiles:
            log_count += self._seed_logs(
                profile, today, weeks_by_username.get(profile.user.username, 4)
            )

        submission_count = 0
        for profile in profiles:
            submission_count += self._seed_submissions(profile, today)

        self.stdout.write(self.style.SUCCESS("Demo data seeded successfully."))
        self.stdout.write("")
        self.stdout.write("Login credentials:")
        self.stdout.write(f"  Admin     : admin / {ADMIN_PASSWORD}")
        self.stdout.write(f"  Advisor 1 : advisor1 / {ADVISOR_PASSWORD}")
        self.stdout.write(f"  Advisor 2 : advisor2 / {ADVISOR_PASSWORD}")
        self.stdout.write(f"  Student 1 : student1 / {STUDENT_PASSWORD}")
        self.stdout.write(f"  Student 2 : student2 / {STUDENT_PASSWORD}")
        self.stdout.write(f"  Student 3 : student3 / {STUDENT_PASSWORD}")
        self.stdout.write(f"  Student 4 : student4 / {STUDENT_PASSWORD}")
        self.stdout.write("")
        self.stdout.write(
            f"Created/updated {len(profiles)} profiles, {log_count} daily logs, "
            f"{submission_count} submissions."
        )

    # ------------------------------------------------------------------ utils
    def _make_user(self, username, email, first, last, role, password, **extra):
        user, _ = User.objects.get_or_create(username=username)
        user.email = email
        user.first_name = first
        user.last_name = last
        user.role = role
        for key, value in extra.items():
            setattr(user, key, value)
        user.is_active = True
        user.set_password(password)  # PBKDF2 + per-user salt
        user.save()
        return user

    def _seed_logs(self, profile: StudentProfile, today: date, weeks: int = 4) -> int:
        tz = timezone.get_current_timezone()
        created = 0
        index = 0
        for week in range(weeks, -1, -1):
            week_start = today - timedelta(days=today.weekday(), weeks=week)
            for day_offset in range(5):  # Mon-Fri
                work_date = week_start + timedelta(days=day_offset)
                if work_date > today:
                    continue
                index += 1
                clock_in = timezone.make_aware(
                    datetime.combine(work_date, time(8, 0)), tz
                )
                clock_out = timezone.make_aware(
                    datetime.combine(work_date, time(16, 30)), tz
                )

                days_ago = (today - work_date).days
                if days_ago <= 3:
                    status = STATUS_PENDING
                    reviewer = None
                    reviewed_at = None
                    remarks = ""
                elif profile.user.username == "student2" and day_offset == 2 and week == 2:
                    status = STATUS_REJECTED
                    reviewer = profile.advisor
                    reviewed_at = timezone.now() - timedelta(days=days_ago - 1)
                    remarks = "Task narrative is too vague. Please resubmit with specifics."
                else:
                    status = STATUS_APPROVED
                    reviewer = profile.advisor
                    reviewed_at = timezone.now() - timedelta(days=max(days_ago - 2, 1))
                    remarks = "Verified against mentor endorsement."

                DailyLog.objects.update_or_create(
                    student=profile,
                    work_date=work_date,
                    defaults={
                        "clock_in": clock_in,
                        "clock_out": clock_out,
                        "tasks": TASKS[index % len(TASKS)],
                        "status": status,
                        "remarks": remarks,
                        "reviewed_by": reviewer,
                        "reviewed_at": reviewed_at,
                    },
                )
                created += 1
        return created

    def _seed_submissions(self, profile: StudentProfile, today: date) -> int:
        count = 0
        weekly_specs = [
            (1, "Orientation and onboarding summary", STATUS_APPROVED, 95.0,
             "Well documented. Keep it up."),
            (2, "Weekly progress report - sprint 2", STATUS_APPROVED, 91.5,
             "Good detail on testing activities."),
            (3, "Weekly progress report - sprint 3", STATUS_PENDING, None, ""),
        ]
        for week, title, status, score, feedback in weekly_specs:
            count += self._ensure_submission(
                profile,
                kind=Submission.Kind.WEEKLY,
                week_number=week,
                title=title,
                status=status,
                score=score,
                feedback=feedback,
                lines=[
                    f"Week {week} report for {profile.user.full_name}",
                    f"Company: {profile.company}",
                    f"Student number: {profile.student_number}",
                    "Rendered hours and tasks are attached in the log summary.",
                ],
            )

        count += self._ensure_submission(
            profile,
            kind=Submission.Kind.MILESTONE,
            week_number=None,
            title="Capstone proposal defense",
            status=STATUS_PENDING,
            score=None,
            feedback="",
            lines=[
                f"Capstone milestone for {profile.user.full_name}",
                f"Program: {profile.program}",
                "Proposal deck and architecture diagram included.",
            ],
        )
        return count

    def _ensure_submission(self, profile, kind, week_number, title, status, score,
                           feedback, lines) -> int:
        submission, created = Submission.objects.get_or_create(
            student=profile,
            kind=kind,
            week_number=week_number,
            defaults={
                "title": title,
                "status": status,
                "score": score,
                "feedback": feedback,
            },
        )
        if not created:
            submission.title = title
            submission.status = status
            submission.score = score
            submission.feedback = feedback
            if status != STATUS_PENDING:
                submission.reviewed_by = profile.advisor
                submission.reviewed_at = timezone.now()
            submission.save()
            return 0

        if status != STATUS_PENDING:
            submission.reviewed_by = profile.advisor
            submission.reviewed_at = timezone.now()

        label = f"week-{week_number}" if week_number else "milestone"
        pdf_bytes = build_pdf(title, lines)
        submission.file.save(
            f"{label}-{profile.student_number}.pdf",
            ContentFile(pdf_bytes),
            save=False,
        )
        submission.mime_type = "application/pdf"
        submission.save()
        return 1
