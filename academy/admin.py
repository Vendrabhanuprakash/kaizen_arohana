from django.contrib import admin, messages
from django.db import transaction
from django.utils import timezone
from .views import internship_completion
from django.utils.html import format_html
from .models import (
    Course,
    CourseSection,
    Lesson,
    QuizQuestion,
    InternshipTrack,
    WeeklyMilestone,
    InternshipEnrollment,
    CapstoneSubmission,
    Certificate,
    InternshipDay,
    InternshipTaskStatus,
    MentorQuestion,
    WeeklySubmission,
    RedeemCode,
    CertificatePayment,
    InternshipPayment,
)


# --- Inlines so you can build full courses & weekly roadmaps on one page ---

class LessonInline(admin.StackedInline):
    model = Lesson
    extra = 1
    prepopulated_fields = {"slug": ("title",)}


class QuizQuestionInline(admin.TabularInline):
    model = QuizQuestion
    extra = 2


@admin.register(CourseSection)
class CourseSectionAdmin(admin.ModelAdmin):
    list_display = ("title", "course", "order")
    list_filter = ("course",)
    inlines = [LessonInline, QuizQuestionInline]


class CourseSectionInline(admin.TabularInline):
    model = CourseSection
    extra = 1


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("title", "domain", "estimated_hours", "is_published", "is_test")
    list_filter = ("is_published", "domain")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [CourseSectionInline]


class WeeklyMilestoneInline(admin.StackedInline):
    model = WeeklyMilestone
    extra = 1


@admin.register(InternshipTrack)
class InternshipTrackAdmin(admin.ModelAdmin):
    list_display = ("title", "domain", "duration_weeks", "enrollment_price_inr", "certificate_price_inr", "recommended_course", "is_active", "is_test")
    list_filter = ("duration_weeks", "is_active", "domain")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [WeeklyMilestoneInline]


# --- One-Click Capstone Review & Certificate Issuance ---

@admin.action(description="Approve eligible capstones and issue certificates")
def approve_and_certify_internships(modeladmin, request, queryset):
    approved_count = 0
    skipped_count = 0
    for submission in queryset.select_related("enrollment__track"):
        enrollment = submission.enrollment
        if enrollment.status != "SUBMITTED":
            skipped_count += 1
            continue
        has_daily = InternshipDay.objects.filter(milestone__track=enrollment.track).exists()
        if (has_daily and not internship_completion(enrollment)) or (not enrollment.track.is_test and timezone.localdate() < enrollment.end_date):
            skipped_count += 1
            continue
        with transaction.atomic():
            Certificate.objects.get_or_create(student=enrollment.student, cert_type="INTERNSHIP", internship_enrollment=enrollment, defaults={"price_inr": enrollment.certificate_price_inr})
            enrollment.status = "COMPLETED"
            enrollment.save(update_fields=["status"])
        approved_count += 1
    modeladmin.message_user(request, f"{approved_count} approved; {skipped_count} skipped (not eligible).")


@admin.action(description="Request changes to capstone")
def request_capstone_changes(modeladmin, request, queryset):
    for submission in queryset.select_related("enrollment"):
        if submission.enrollment.status == "SUBMITTED" and submission.reviewer_notes.strip():
            submission.enrollment.status = "CHANGES_REQUESTED"
            submission.enrollment.save(update_fields=["status"])


@admin.register(CapstoneSubmission)
class CapstoneSubmissionAdmin(admin.ModelAdmin):
    list_display = (
        "enrollment",
        "clickable_github",
        "clickable_live_demo",
        "clickable_video",
        "enrollment_status",
        "submitted_at",
    )
    list_filter = ("enrollment__status", "submitted_at")
    search_fields = ("enrollment__intern_id", "enrollment__student__username", "enrollment__student__profile__full_name")
    actions = [approve_and_certify_internships, request_capstone_changes]

    @admin.display(description="Enrollment Status")
    def enrollment_status(self, obj):
        return obj.enrollment.get_status_display()

    @admin.display(description="GitHub Repo")
    def clickable_github(self, obj):
        return format_html('<a href="{}" target="_blank" rel="noopener">Open Repo ↗</a>', obj.github_repo_url)

    @admin.display(description="Live Demo")
    def clickable_live_demo(self, obj):
        return format_html('<a href="{}" target="_blank" rel="noopener">Open Site ↗</a>', obj.live_demo_url)

    @admin.display(description="Walkthrough Video")
    def clickable_video(self, obj):
        return format_html('<a href="{}" target="_blank" rel="noopener">Watch Video ↗</a>', obj.video_explanation_url)


@admin.register(InternshipEnrollment)
class InternshipEnrollmentAdmin(admin.ModelAdmin):
    list_display = ("intern_id", "student", "track", "project_choice", "readiness_score", "start_date", "end_date", "status")
    list_filter = ("status", "project_choice", "track__duration_weeks")
    search_fields = ("intern_id", "student__username", "student__profile__full_name")


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ("certificate_id", "student", "cert_type", "issued_at")
    list_filter = ("cert_type",)
    search_fields = ("certificate_id", "student__username", "student__profile__full_name")

class InternshipDayInline(admin.StackedInline):
    model = InternshipDay
    extra = 0


@admin.register(WeeklyMilestone)
class WeeklyMilestoneAdmin(admin.ModelAdmin):
    list_display = ("track", "week_number", "title")
    list_filter = ("track",)
    inlines = [InternshipDayInline]



@admin.register(InternshipTaskStatus)
class InternshipTaskStatusAdmin(admin.ModelAdmin):
    list_display = ("enrollment", "day", "stage", "knowledge_checked", "updated_at")
    list_filter = ("stage", "knowledge_checked", "enrollment__track")
    search_fields = ("enrollment__intern_id", "enrollment__student__username", "day__title")
    readonly_fields = ("updated_at",)


@admin.register(MentorQuestion)
class MentorQuestionAdmin(admin.ModelAdmin):
    list_display = ("enrollment", "day", "status", "created_at", "answered_at")
    list_filter = ("status", "enrollment__track")
    search_fields = ("enrollment__intern_id", "enrollment__student__username", "question", "response")
    readonly_fields = ("created_at", "answered_at")
    fields = ("enrollment", "day", "question", "response", "status", "created_at", "answered_at")

    def save_model(self, request, obj, form, change):
        if obj.response.strip():
            obj.status = "ANSWERED"
            if not obj.answered_at:
                obj.answered_at = timezone.now()
        super().save_model(request, obj, form, change)


@admin.action(description="Approve selected weekly submissions")
def approve_weekly(modeladmin, request, queryset):
    count = queryset.filter(status="SUBMITTED").update(status="APPROVED")
    modeladmin.message_user(request, f"{count} weekly submissions approved.")


@admin.action(description="Request changes (reviewer notes required)")
def request_weekly_changes(modeladmin, request, queryset):
    count = 0
    for item in queryset.filter(status="SUBMITTED"):
        if item.reviewer_notes.strip():
            item.status = "CHANGES_REQUESTED"
            item.save(update_fields=["status"])
            count += 1
    modeladmin.message_user(request, f"{count} submissions returned for changes.")


@admin.register(WeeklySubmission)
class WeeklySubmissionAdmin(admin.ModelAdmin):
    list_display = ("enrollment", "milestone", "status", "submitted_at")
    list_filter = ("status", "milestone__track")
    search_fields = ("enrollment__intern_id", "github_repo_url")
    readonly_fields = ("enrollment", "milestone", "github_repo_url", "work_summary", "status", "submitted_at")
    actions = [approve_weekly, request_weekly_changes]
    def has_add_permission(self, request):
        return False


@admin.register(RedeemCode)
class RedeemCodeAdmin(admin.ModelAdmin):
    list_display = ("code", "discount_type", "discount_value", "active", "test_only", "expires_at", "usage_limit", "used_count")
    list_filter = ("active", "test_only", "discount_type")
    search_fields = ("code",)

    @admin.display(description="Reserved / used")
    def used_count(self, obj):
        return obj.checkouts.count() + obj.internship_checkouts.count()


@admin.register(CertificatePayment)
class CertificatePaymentAdmin(admin.ModelAdmin):
    list_display = ("certificate", "status", "amount_paise", "is_test", "order_id", "created_at")
    list_filter = ("status", "is_test")
    search_fields = ("certificate__certificate_id", "order_id", "payment_id")
    readonly_fields = [field.name for field in CertificatePayment._meta.fields]
    def has_add_permission(self, request):
        return False
    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(InternshipPayment)
class InternshipPaymentAdmin(admin.ModelAdmin):
    list_display = ("student", "track", "status", "amount_paise", "is_test", "created_at")
    list_filter = ("status", "is_test", "track")
    search_fields = ("student__username", "order_id", "payment_id")
    readonly_fields = [field.name for field in InternshipPayment._meta.fields]
    def has_add_permission(self, request):
        return False
    def has_delete_permission(self, request, obj=None):
        return False
