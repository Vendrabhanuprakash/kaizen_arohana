from django.contrib import admin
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
    list_display = ("title", "domain", "estimated_hours", "is_published")
    list_filter = ("is_published", "domain")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [CourseSectionInline]


class WeeklyMilestoneInline(admin.StackedInline):
    model = WeeklyMilestone
    extra = 1


@admin.register(InternshipTrack)
class InternshipTrackAdmin(admin.ModelAdmin):
    list_display = ("title", "domain", "duration_weeks", "recommended_course", "is_active")
    list_filter = ("duration_weeks", "is_active", "domain")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [WeeklyMilestoneInline]


# --- One-Click Capstone Review & Certificate Issuance ---

@admin.action(description="Approve selected submissions & issue Internship Certificates")
def approve_and_certify_internships(modeladmin, request, queryset):
    approved_count = 0
    for submission in queryset.select_related("enrollment", "enrollment__student"):
        enrollment = submission.enrollment
        enrollment.status = "COMPLETED"
        enrollment.save(update_fields=["status"])

        Certificate.objects.get_or_create(
            student=enrollment.student,
            cert_type="INTERNSHIP",
            internship_enrollment=enrollment,
        )
        approved_count += 1

    modeladmin.message_user(
        request,
        f"{approved_count} internship submission(s) approved and QR-verified certificates issued.",
    )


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
    actions = [approve_and_certify_internships]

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
    list_display = ("intern_id", "student", "track", "start_date", "end_date", "status")
    list_filter = ("status", "track__duration_weeks")
    search_fields = ("intern_id", "student__username", "student__profile__full_name")


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ("certificate_id", "student", "cert_type", "issued_at")
    list_filter = ("cert_type",)
    search_fields = ("certificate_id", "student__username", "student__profile__full_name")