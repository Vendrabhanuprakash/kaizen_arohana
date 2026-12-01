import uuid
from datetime import timedelta
from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models
from django.utils import timezone
from django.utils.text import slugify


# ==========================================
# 1. SELF-PACED COURSES (Documentation + Quiz)
# ==========================================

class Course(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    domain = models.CharField(max_length=100, help_text="e.g., Backend Engineering, AI & ML")
    short_description = models.TextField(max_length=400)
    estimated_hours = models.PositiveIntegerField(default=10)
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class CourseSection(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="sections")
    title = models.CharField(max_length=200)
    order = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return f"{self.course.title} — Sec {self.order}: {self.title}"


class Lesson(models.Model):
    section = models.ForeignKey(CourseSection, on_delete=models.CASCADE, related_name="lessons")
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, blank=True)
    content_markdown = models.TextField(
        help_text="Write original documentation-style tutorial content in Markdown."
    )
    official_docs_url = models.URLField(
        blank=True,
        help_text="Link to official documentation (e.g., docs.djangoproject.com).",
    )
    order = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["order"]
        unique_together = ("section", "slug")

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.section.title} -> {self.title}"


class QuizQuestion(models.Model):
    OPTION_CHOICES = [("A", "Option A"), ("B", "Option B"), ("C", "Option C"), ("D", "Option D")]

    section = models.ForeignKey(CourseSection, on_delete=models.CASCADE, related_name="questions")
    question_text = models.TextField()
    option_a = models.CharField(max_length=255)
    option_b = models.CharField(max_length=255)
    option_c = models.CharField(max_length=255)
    option_d = models.CharField(max_length=255)
    correct_option = models.CharField(max_length=1, choices=OPTION_CHOICES)

    def __str__(self):
        return f"Quiz ({self.section.title}): {self.question_text[:50]}"


class LessonProgress(models.Model):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE)
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("student", "lesson")


class SectionQuizAttempt(models.Model):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    section = models.ForeignKey(CourseSection, on_delete=models.CASCADE)
    score_percent = models.PositiveIntegerField()
    passed = models.BooleanField(default=False)
    attempted_at = models.DateTimeField(auto_now=True)


# ==========================================
# 2. INTERNSHIPS (EduSkills-Style Timeline)
# ==========================================

class InternshipTrack(models.Model):
    DURATION_CHOICES = [
        (4, "4 Weeks (Foundational Sprint)"),
        (8, "8 Weeks (Standard Industry Track)"),
        (14, "14 Weeks (Comprehensive Capstone Track)"),
    ]

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    domain = models.CharField(max_length=100)
    duration_weeks = models.PositiveIntegerField(choices=DURATION_CHOICES, default=8)
    overview = models.TextField()
    recommended_course = models.ForeignKey(
        Course,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="Optional self-paced course students can study before building.",
    )
    is_active = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(f"{self.title}-{self.duration_weeks}w")
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} ({self.duration_weeks} Weeks)"


class WeeklyMilestone(models.Model):
    track = models.ForeignKey(InternshipTrack, on_delete=models.CASCADE, related_name="milestones")
    week_number = models.PositiveIntegerField()
    title = models.CharField(max_length=200)
    objectives_markdown = models.TextField(help_text="What the intern learns and builds this week.")
    deliverable_summary = models.CharField(max_length=255)

    class Meta:
        ordering = ["week_number"]
        unique_together = ("track", "week_number")

    def __str__(self):
        return f"{self.track.title} — Week {self.week_number}: {self.title}"


class InternshipEnrollment(models.Model):
    STATUS_CHOICES = [
        ("ACTIVE", "In Progress"),
        ("SUBMITTED", "Capstone Submitted (Under Review)"),
        ("CHANGES_REQUESTED", "Changes Requested"),
        ("COMPLETED", "Completed & Certified"),
    ]

    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="internships")
    track = models.ForeignKey(InternshipTrack, on_delete=models.CASCADE, related_name="enrollments")
    intern_id = models.CharField(max_length=30, unique=True, editable=False)
    start_date = models.DateField(default=timezone.localdate)
    end_date = models.DateField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="ACTIVE")
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("student", "track")

    def save(self, *args, **kwargs):
        if not self.intern_id:
            year = timezone.localdate().year
            short_hex = uuid.uuid4().hex[:6].upper()
            self.intern_id = f"KA-INT-{year}-{short_hex}"
        if not self.end_date:
            self.end_date = self.start_date + timedelta(weeks=self.track.duration_weeks)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.intern_id} — {self.student.username} ({self.track.title})"


github_url_validator = RegexValidator(
    regex=r"^https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/?$",
    message="Enter a valid GitHub repository URL (e.g., https://github.com/username/project-repo).",
)


class CapstoneSubmission(models.Model):
    enrollment = models.OneToOneField(
        InternshipEnrollment,
        on_delete=models.CASCADE,
        related_name="submission",
    )
    github_repo_url = models.URLField(validators=[github_url_validator])
    live_demo_url = models.URLField(help_text="Active hosted URL (Render, Vercel, GitHub Pages, etc.).")
    video_explanation_url = models.URLField(
        help_text="Unlisted YouTube or Google Drive link explaining your code & demo."
    )
    project_summary = models.TextField(max_length=1000)
    reviewer_notes = models.TextField(blank=True, help_text="Admin feedback if changes are requested.")
    submitted_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Submission for {self.enrollment.intern_id}"


# ==========================================
# 3. VERIFIABLE CERTIFICATES
# ==========================================

class Certificate(models.Model):
    CERT_TYPE_CHOICES = [
        ("COURSE", "Course Completion"),
        ("INTERNSHIP", "Internship Completion"),
    ]

    certificate_id = models.CharField(max_length=32, unique=True, editable=False)
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="certificates")
    cert_type = models.CharField(max_length=15, choices=CERT_TYPE_CHOICES)
    course = models.ForeignKey(Course, on_delete=models.SET_NULL, null=True, blank=True)
    internship_enrollment = models.OneToOneField(
        InternshipEnrollment, on_delete=models.SET_NULL, null=True, blank=True
    )
    issued_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.certificate_id:
            year = timezone.localdate().year
            prefix = "KA-CRS" if self.cert_type == "COURSE" else "KA-CRT"
            short_hex = uuid.uuid4().hex[:6].upper()
            self.certificate_id = f"{prefix}-{year}-{short_hex}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.certificate_id} ({self.student.username})"