from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html

from .models import DailyLog, StudentProfile, Submission, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("username", "email", "first_name", "last_name", "role", "is_staff")
    list_filter = ("role", "is_staff", "is_superuser", "is_active")
    fieldsets = BaseUserAdmin.fieldsets + (("OJT role", {"fields": ("role",)}),)
    add_fieldsets = BaseUserAdmin.add_fieldsets + (("OJT role", {"fields": ("role", "email")}),)


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ("student_number", "user", "program", "company", "advisor",
                    "required_hours", "start_date", "end_date")
    list_filter = ("advisor", "program", "company")
    search_fields = ("student_number", "user__username", "user__first_name",
                     "user__last_name", "company")


@admin.register(DailyLog)
class DailyLogAdmin(admin.ModelAdmin):
    list_display = ("student", "work_date", "clock_in", "clock_out",
                    "hours_rendered", "status", "reviewed_by")
    list_filter = ("status", "work_date")
    search_fields = ("student__student_number", "student__user__username", "tasks")
    date_hierarchy = "work_date"


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ("student", "kind", "week_number", "title", "status",
                    "score", "submitted_at", "file_link")
    list_filter = ("kind", "status")
    search_fields = ("student__student_number", "student__user__username", "title")

    @admin.display(description="File")
    def file_link(self, obj):
        if not obj.file:
            return "-"
        return format_html('<a href="{}" target="_blank" rel="noopener">download</a>',
                           obj.get_download_url())
