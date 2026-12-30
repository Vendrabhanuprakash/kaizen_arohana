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
    is_test = models.BooleanField(default=False, help_text="Staff-only test course")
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
        help_text="Write original module-style tutorial content in Markdown."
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


class LessonPractice(models.Model):
    """A formative activity result; kept separately from certificate requirements."""
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE)
    attempts = models.PositiveIntegerField(default=0)
    passed = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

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
        (1, "1 Week (Staff Test)"),
        (4, "4 Weeks (Legacy)"),
        (8, "8 Weeks (Core Full Stack)"),
        (12, "12 Weeks (Intermediate Full Stack)"),
        (14, "14 Weeks (Legacy)"),
        (16, "16 Weeks (Advanced Full Stack)"),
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
    is_test = models.BooleanField(default=False, help_text="Staff-only test internship")
    certificate_price_inr = models.PositiveIntegerField(default=0, help_text="Optional certificate price")
    enrollment_price_inr = models.PositiveIntegerField(default=0, help_text="One-time internship admission price; completion certificate included.")
    paid_certificate_enabled = models.BooleanField(default=False, help_text="Enable only for future enrollments in independently offered eligible optional paid credentials; never for promised-free certificates.")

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
    certificate_price_inr = models.PositiveIntegerField(default=0, help_text="Price disclosed and recorded at enrollment; existing free commitments remain free.")
    project_choice = models.CharField(
        max_length=20,
        blank=True,
        choices=[
            ("OPPORTUNITY", "Opportunity Tracker"),
            ("EXPENSE", "Expense Tracker"),
            ("LIBRARY", "Library Management"),
            ("PLACEMENT", "Placement Preparation Tracker"),
            ("AI_CHATBOT", "Student Support Chatbot"),
            ("RESUME_AI", "AI Resume Analyser"),
            ("DOC_QA", "Document Question Answering"),
            ("STUDY_AI", "AI Study Assistant"),
        ],
    )
    readiness_score = models.PositiveSmallIntegerField(null=True, blank=True)
    readiness_completed_at = models.DateTimeField(null=True, blank=True)
    orientation_completed_at = models.DateTimeField(null=True, blank=True)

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
    price_inr = models.PositiveIntegerField(default=0, help_text="Price snapshot at issuance. Zero means free.")

    def save(self, *args, **kwargs):
        if not self.certificate_id:
            year = timezone.localdate().year
            prefix = "KA-CRS" if self.cert_type == "COURSE" else "KA-CRT"
            short_hex = uuid.uuid4().hex[:6].upper()
            self.certificate_id = f"{prefix}-{year}-{short_hex}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.certificate_id} ({self.student.username})"

class InternshipDay(models.Model):
    milestone = models.ForeignKey(WeeklyMilestone, on_delete=models.CASCADE, related_name="days")
    day_number = models.PositiveSmallIntegerField()
    title = models.CharField(max_length=200)
    instructions = models.TextField()
    is_submission = models.BooleanField(default=False)

    class Meta:
        ordering = ["day_number"]
        constraints = [
            models.UniqueConstraint(fields=["milestone", "day_number"], name="unique_internship_day"),
            models.CheckConstraint(condition=models.Q(day_number__gte=1, day_number__lte=7), name="internship_day_range"),
        ]

    def __str__(self):
        return f"{self.milestone} / Day {self.day_number}"


class InternshipDayProgress(models.Model):
    enrollment = models.ForeignKey(InternshipEnrollment, on_delete=models.CASCADE, related_name="day_progress")
    day = models.ForeignKey(InternshipDay, on_delete=models.CASCADE)
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["enrollment", "day"], name="unique_internship_day_progress")]


class InternshipTaskStatus(models.Model):
    STAGE_CHOICES = [
        ("LEARNING", "Learning"),
        ("BUILDING", "Building"),
        ("TESTING", "Testing"),
        ("READY", "Ready to submit"),
    ]

    enrollment = models.ForeignKey(InternshipEnrollment, on_delete=models.CASCADE, related_name="task_statuses")
    day = models.ForeignKey(InternshipDay, on_delete=models.CASCADE, related_name="task_statuses")
    stage = models.CharField(max_length=12, choices=STAGE_CHOICES, default="LEARNING")
    knowledge_checked = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["enrollment", "day"], name="unique_internship_task_status")
        ]

    def __str__(self):
        return f"{self.enrollment.intern_id} — {self.day} — {self.get_stage_display()}"


class MentorQuestion(models.Model):
    STATUS_CHOICES = [
        ("OPEN", "Awaiting mentor response"),
        ("ANSWERED", "Answered"),
    ]

    enrollment = models.ForeignKey(InternshipEnrollment, on_delete=models.CASCADE, related_name="mentor_questions")
    day = models.ForeignKey(InternshipDay, null=True, blank=True, on_delete=models.SET_NULL)
    question = models.TextField(max_length=1500)
    response = models.TextField(blank=True, max_length=3000)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="OPEN")
    created_at = models.DateTimeField(auto_now_add=True)
    answered_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if self.response.strip() and self.status != "ANSWERED":
            self.status = "ANSWERED"
            self.answered_at = timezone.now()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.enrollment.intern_id} — {self.get_status_display()}"


class WeeklySubmission(models.Model):
    STATUS_CHOICES = [
        ("SUBMITTED", "Submitted for review"),
        ("APPROVED", "Approved"),
        ("CHANGES_REQUESTED", "Changes requested"),
    ]
    enrollment = models.ForeignKey(InternshipEnrollment, on_delete=models.CASCADE, related_name="weekly_submissions")
    milestone = models.ForeignKey(WeeklyMilestone, on_delete=models.CASCADE)
    github_repo_url = models.URLField(validators=[github_url_validator])
    work_summary = models.TextField(max_length=2000)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="SUBMITTED")
    reviewer_notes = models.TextField(blank=True)
    submitted_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["enrollment", "milestone"], name="unique_weekly_submission")]

    def __str__(self):
        return f"{self.enrollment.intern_id} — Week {self.milestone.week_number}"


class RedeemCode(models.Model):
    code = models.CharField(max_length=40, unique=True)
    active = models.BooleanField(default=True)
    discount_type = models.CharField(max_length=10, choices=[("PERCENT", "Percentage"), ("FIXED", "Fixed INR")])
    discount_value = models.PositiveIntegerField()
    expires_at = models.DateTimeField(null=True, blank=True)
    usage_limit = models.PositiveIntegerField(null=True, blank=True)
    test_only = models.BooleanField(default=True)

    def clean(self):
        from django.core.exceptions import ValidationError
        if not self.code.strip():
            raise ValidationError({"code": "Enter a redeem code."})
        if not self.discount_value or (self.discount_type == "PERCENT" and self.discount_value > 100):
            raise ValidationError({"discount_value": "Enter a positive discount; percentage cannot exceed 100."})
        if self.usage_limit == 0:
            raise ValidationError({"usage_limit": "Use a positive limit or leave blank."})

    def save(self, *args, **kwargs):
        self.code = self.code.strip().upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.code


class CertificatePayment(models.Model):
    certificate = models.OneToOneField(Certificate, on_delete=models.PROTECT, related_name="checkout")
    coupon = models.ForeignKey(RedeemCode, null=True, blank=True, on_delete=models.PROTECT, related_name="checkouts")
    list_price_paise = models.PositiveIntegerField()
    amount_paise = models.PositiveIntegerField()
    status = models.CharField(max_length=15, choices=[("PENDING", "Pending"), ("PAID", "Paid"), ("REDEEMED", "Redeemed"), ("REFUNDED", "Refunded")], default="PENDING")
    is_test = models.BooleanField(default=True)
    order_id = models.CharField(max_length=80, unique=True, null=True, blank=True)
    payment_id = models.CharField(max_length=80, unique=True, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    @property
    def unlocked(self):
        return self.status in {"PAID", "REDEEMED"}

    @property
    def total_inr(self):
        from decimal import Decimal
        return Decimal(self.amount_paise) / 100


class InternshipPayment(models.Model):
    """A pending checkout is deliberately not an internship enrollment."""
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    track = models.ForeignKey(InternshipTrack, on_delete=models.PROTECT)
    enrollment = models.OneToOneField(InternshipEnrollment, null=True, blank=True, on_delete=models.PROTECT, related_name="admission_payment")
    coupon = models.ForeignKey(RedeemCode, null=True, blank=True, on_delete=models.PROTECT, related_name="internship_checkouts")
    list_price_paise = models.PositiveIntegerField()
    amount_paise = models.PositiveIntegerField()
    status = models.CharField(max_length=15, choices=[("PENDING", "Pending"), ("PAID", "Paid"), ("REDEEMED", "Redeemed"), ("REFUNDED", "Refunded — review"), ("SUPERSEDED", "Replaced checkout"), ("DUPLICATE", "Duplicate capture — review")], default="PENDING")
    is_test = models.BooleanField(default=False)
    order_id = models.CharField(max_length=80, unique=True, null=True, blank=True)
    payment_id = models.CharField(max_length=80, unique=True, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["student", "track"], condition=models.Q(status="PENDING"), name="unique_pending_internship_payment")]
