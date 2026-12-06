import base64
from io import BytesIO
import markdown
import qrcode
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from accounts.models import StudentProfile
from .forms import CapstoneSubmissionForm
from .models import (
    CapstoneSubmission,
    Certificate,
    Course,
    CourseSection,
    InternshipEnrollment,
    InternshipTrack,
    Lesson,
    LessonProgress,
    SectionQuizAttempt,
)
import json
import subprocess
import sys
from django.http import JsonResponse
from django.views.decorators.http import require_POST

def _generate_qr_base64(url: str) -> str:
    """Generates a crisp base64 PNG QR code for Offer Letters & Certificates."""
    qr = qrcode.QRCode(version=1, box_size=6, border=2)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0D2818", back_color="white")
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode("utf-8")


def _try_issue_course_certificate(student, course):
    """Issues a COURSE certificate only when 100% of lessons and quizzes are completed."""
    all_lesson_ids = set(
        Lesson.objects.filter(section__course=course).values_list("id", flat=True)
    )
    completed_lesson_ids = set(
        LessonProgress.objects.filter(
            student=student, lesson__section__course=course
        ).values_list("lesson_id", flat=True)
    )
    if not all_lesson_ids or not all_lesson_ids.issubset(completed_lesson_ids):
        return None

    quiz_section_ids = set(
        CourseSection.objects.filter(course=course, questions__isnull=False)
        .distinct()
        .values_list("id", flat=True)
    )
    passed_section_ids = set(
        SectionQuizAttempt.objects.filter(
            student=student, section__course=course, passed=True
        ).values_list("section_id", flat=True)
    )
    if not quiz_section_ids.issubset(passed_section_ids):
        return None

    cert, _ = Certificate.objects.get_or_create(
        student=student,
        cert_type="COURSE",
        course=course,
    )
    return cert


# ==========================================
# PUBLIC LANDING & DASHBOARD
# ==========================================

def home_view(request):
    featured_courses = Course.objects.filter(is_published=True)[:3]
    featured_tracks = InternshipTrack.objects.filter(is_active=True)[:3]
    return render(
        request,
        "academy/home.html",
        {"featured_courses": featured_courses, "featured_tracks": featured_tracks},
    )


@login_required
def dashboard_view(request):
    enrollments = InternshipEnrollment.objects.filter(student=request.user).select_related("track")
    certificates = Certificate.objects.filter(student=request.user).select_related(
        "course", "internship_enrollment__track"
    )

    completed_lesson_ids = set(
        LessonProgress.objects.filter(student=request.user).values_list("lesson_id", flat=True)
    )
    active_courses = []
    for course in Course.objects.filter(is_published=True).prefetch_related("sections__lessons"):
        total_lessons = sum(sec.lessons.count() for sec in course.sections.all())
        if total_lessons > 0:
            done = sum(
                1 for sec in course.sections.all() for l in sec.lessons.all() if l.id in completed_lesson_ids
            )
            if done > 0:
                active_courses.append({
                    "course": course,
                    "done": done,
                    "total": total_lessons,
                    "percent": int((done / total_lessons) * 100),
                })

    return render(
        request,
        "academy/dashboard.html",
        {
            "enrollments": enrollments,
            "certificates": certificates,
            "active_courses": active_courses,
        },
    )


# ==========================================
# SELF-PACED COURSES (Documentation + Quiz)
# ==========================================

def course_list_view(request):
    domain = request.GET.get("domain", "").strip()
    query = request.GET.get("q", "").strip()

    courses = Course.objects.filter(is_published=True).prefetch_related("sections__lessons")
    domains = (
        Course.objects.filter(is_published=True)
        .values_list("domain", flat=True)
        .distinct()
    )
    if domain:
        courses = courses.filter(domain__iexact=domain)
    if query:
        courses = courses.filter(
            Q(title__icontains=query) | Q(short_description__icontains=query)
        )

    return render(
        request,
        "academy/course_list.html",
        {
            "courses": courses,
            "domains": domains,
            "selected_domain": domain,
            "query": query,
        },
    )

@login_required
def course_detail_view(request, course_slug):
    course = get_object_or_404(Course, slug=course_slug, is_published=True)
    first_section = course.sections.first()
    if first_section and first_section.lessons.exists():
        return redirect(
            "academy:lesson_detail",
            course_slug=course.slug,
            lesson_slug=first_section.lessons.first().slug,
        )
    return render(request, "academy/course_empty.html", {"course": course})

@login_required
def lesson_detail_view(request, course_slug, lesson_slug):
    course = get_object_or_404(Course, slug=course_slug, is_published=True)
    sections = course.sections.prefetch_related("lessons", "questions").all()
    lesson = get_object_or_404(Lesson, section__course=course, slug=lesson_slug)

    rendered_html = markdown.markdown(
        lesson.content_markdown,
        extensions=["fenced_code", "codehilite", "tables", "toc"],
    )

    ordered_lessons = [l for sec in sections for l in sec.lessons.all()]
    current_idx = ordered_lessons.index(lesson)
    prev_lesson = ordered_lessons[current_idx - 1] if current_idx > 0 else None
    next_lesson = ordered_lessons[current_idx + 1] if current_idx + 1 < len(ordered_lessons) else None
    is_last_in_section = (
        next_lesson is None or next_lesson.section_id != lesson.section_id
    )

    completed_ids = set()
    passed_section_ids = set()
    if request.user.is_authenticated:
        if request.method == "POST" and "mark_complete" in request.POST:
            LessonProgress.objects.get_or_create(student=request.user, lesson=lesson)
            cert = _try_issue_course_certificate(request.user, course)
            if cert:
                messages.success(
                    request,
                    f"Course completed! Certificate ID: {cert.certificate_id}",
                )
                return redirect("academy:certificate_detail", cert_id=cert.certificate_id)

            if is_last_in_section and lesson.section.questions.exists():
                messages.success(request, f"Completed '{lesson.title}'. Take the section quiz next!")
                return redirect(
                    "academy:section_quiz",
                    course_slug=course.slug,
                    section_id=lesson.section.id,
                )
            if next_lesson:
                messages.success(request, f"Completed '{lesson.title}'.")
                return redirect(
                    "academy:lesson_detail",
                    course_slug=course.slug,
                    lesson_slug=next_lesson.slug,
                )
            messages.success(request, f"Lesson '{lesson.title}' marked as completed.")
            return redirect("academy:lesson_detail", course_slug=course.slug, lesson_slug=lesson.slug)

        completed_ids = set(
            LessonProgress.objects.filter(
                student=request.user, lesson__section__course=course
            ).values_list("lesson_id", flat=True)
        )
        passed_section_ids = set(
            SectionQuizAttempt.objects.filter(
                student=request.user, section__course=course, passed=True
            ).values_list("section_id", flat=True)
        )

    total_lessons = len(ordered_lessons)
    progress_percent = int((len(completed_ids) / total_lessons) * 100) if total_lessons else 0

    return render(
        request,
        "academy/lesson_detail.html",
        {
            "course": course,
            "sections": sections,
            "lesson": lesson,
            "rendered_html": rendered_html,
            "completed_ids": completed_ids,
            "passed_section_ids": passed_section_ids,
            "prev_lesson": prev_lesson,
            "next_lesson": next_lesson,
            "is_last_in_section": is_last_in_section,
            "progress_percent": progress_percent,
        },
    )


@login_required
def section_quiz_view(request, course_slug, section_id):
    course = get_object_or_404(Course, slug=course_slug, is_published=True)
    section = get_object_or_404(CourseSection, id=section_id, course=course)
    questions = section.questions.all()

    sections_list = list(course.sections.prefetch_related("lessons").all())
    sec_idx = sections_list.index(section)
    next_section = sections_list[sec_idx + 1] if sec_idx + 1 < len(sections_list) else None
    next_section_first_lesson = next_section.lessons.first() if next_section else None

    if request.method == "POST" and questions.exists():
        correct = sum(
            1
            for q in questions
            if request.POST.get(f"question_{q.id}") == q.correct_option
        )
        score_percent = int((correct / questions.count()) * 100)
        passed = score_percent >= 70

        SectionQuizAttempt.objects.create(
            student=request.user,
            section=section,
            score_percent=score_percent,
            passed=passed,
        )

        if passed:
            cert = _try_issue_course_certificate(request.user, course)
            if cert:
                messages.success(
                    request,
                    f"Passed ({score_percent}%)! Course completed — Certificate ID: {cert.certificate_id}",
                )
                return redirect("academy:certificate_detail", cert_id=cert.certificate_id)

            if next_section_first_lesson:
                messages.success(
                    request,
                    f"Section Quiz Passed ({score_percent}%)! Moving to {next_section.title}.",
                )
                return redirect(
                    "academy:lesson_detail",
                    course_slug=course.slug,
                    lesson_slug=next_section_first_lesson.slug,
                )

            messages.success(
                request,
                f"Section Quiz Passed ({score_percent}%)! Complete any remaining lessons to unlock your certificate.",
            )
        else:
            messages.warning(
                request,
                f"You scored {score_percent}%. You need at least 70% to pass—review the lessons and retry.",
            )

    return render(
        request,
        "academy/section_quiz.html",
        {
            "course": course,
            "section": section,
            "questions": questions,
            "next_section_first_lesson": next_section_first_lesson,
        },
    )

BLOCKED_TOKENS = (
    "import os",
    "from os",
    "import sys",
    "from sys",
    "import subprocess",
    "from subprocess",
    "import shutil",
    "import socket",
    "import pathlib",
    "from pathlib",
    "open(",
    "__import__",
    "eval(",
    "exec(",
)

@login_required
@require_POST
def run_code_view(request):
    """Executes short Python snippets in an isolated subprocess with a strict timeout."""
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"status": "error", "output": "", "error": "Invalid JSON payload."}, status=400)

    code = (payload.get("code") or "").strip()
    if not code:
        return JsonResponse({"status": "error", "output": "", "error": "No code provided."})
    if len(code) > 4000:
        return JsonResponse({"status": "error", "output": "", "error": "Code exceeds 4,000-character limit."})

    lowered = code.lower()
    for token in BLOCKED_TOKENS:
        if token in lowered:
            return JsonResponse({
                "status": "error",
                "output": "",
                "error": f"Blocked operation in sandbox: '{token}' is not allowed.",
            })

    try:
        result = subprocess.run(
            [sys.executable, "-I", "-S", "-c", code],
            capture_output=True,
            text=True,
            timeout=3,
            env={},
        )
        stdout = result.stdout[:4000]
        stderr = result.stderr[:4000]
        status = "ok" if result.returncode == 0 else "error"
        return JsonResponse({"status": status, "output": stdout, "error": stderr})
    except subprocess.TimeoutExpired:
        return JsonResponse({
            "status": "timeout",
            "output": "",
            "error": "Execution timed out (3-second limit). Check for infinite loops or input() calls.",
        })

# ==========================================
# INTERNSHIPS (EduSkills-Style Weekly Roadmap)
# ==========================================

def internship_list_view(request):
    domain = request.GET.get("domain", "").strip()
    duration = request.GET.get("duration", "").strip()

    tracks = InternshipTrack.objects.filter(is_active=True).prefetch_related("milestones")
    domains = (
        InternshipTrack.objects.filter(is_active=True)
        .values_list("domain", flat=True)
        .distinct()
    )
    if domain:
        tracks = tracks.filter(domain__iexact=domain)
    if duration.isdigit():
        tracks = tracks.filter(duration_weeks=int(duration))

    user_enrolled_ids = set()
    if request.user.is_authenticated:
        user_enrolled_ids = set(
            InternshipEnrollment.objects.filter(student=request.user).values_list("track_id", flat=True)
        )

    return render(
        request,
        "academy/internship_list.html",
        {
            "tracks": tracks,
            "domains": domains,
            "selected_domain": domain,
            "selected_duration": duration,
            "user_enrolled_ids": user_enrolled_ids,
        },
    )


@login_required
def internship_enroll_view(request, slug):
    track = get_object_or_404(InternshipTrack, slug=slug, is_active=True)
    profile, _ = StudentProfile.objects.get_or_create(
        user=request.user,
        defaults={"full_name": request.user.get_full_name() or request.user.username},
    )
    if not profile.is_internship_ready():
        messages.warning(
            request,
            "Complete your Full Name, College Name, Roll Number, and Branch first so they appear on your Offer Letter.",
        )
        return redirect("accounts:profile")

    enrollment, created = InternshipEnrollment.objects.get_or_create(
        student=request.user,
        track=track,
    )
    if created:
        messages.success(request, f"Enrolled in {track.title}! Offer Letter ID: {enrollment.intern_id}")
    return redirect("academy:internship_workspace", slug=track.slug)


@login_required
def internship_workspace_view(request, slug):
    track = get_object_or_404(InternshipTrack, slug=slug)
    enrollment = get_object_or_404(InternshipEnrollment, student=request.user, track=track)
    milestones = track.milestones.all()
    existing_submission = CapstoneSubmission.objects.filter(enrollment=enrollment).first()
    issued_certificate = Certificate.objects.filter(internship_enrollment=enrollment).first()

    if request.method == "POST":
        form = CapstoneSubmissionForm(request.POST, instance=existing_submission)
        if form.is_valid():
            submission = form.save(commit=False)
            submission.enrollment = enrollment
            submission.save()
            enrollment.status = "SUBMITTED"
            enrollment.save(update_fields=["status"])
            messages.success(request, "Capstone links submitted! Your project is now queued for review.")
            return redirect("academy:internship_workspace", slug=track.slug)
        else:
            messages.error(request, "Please check your URLs—GitHub link must be https://github.com/username/repo.")
    else:
        form = CapstoneSubmissionForm(instance=existing_submission)

    return render(
        request,
        "academy/internship_workspace.html",
        {
            "track": track,
            "enrollment": enrollment,
            "milestones": milestones,
            "form": form,
            "existing_submission": existing_submission,
            "issued_certificate": issued_certificate,
        },
    )


@login_required
def offer_letter_view(request, slug):
    track = get_object_or_404(InternshipTrack, slug=slug)
    enrollment = get_object_or_404(InternshipEnrollment, student=request.user, track=track)
    verify_url = request.build_absolute_uri(f"{reverse('academy:verify_certificate')}?id={enrollment.intern_id}")
    qr_code = _generate_qr_base64(verify_url)
    return render(
        request,
        "academy/offer_letter.html",
        {"enrollment": enrollment, "qr_code": qr_code, "verify_url": verify_url},
    )


# ==========================================
# CERTIFICATES & PUBLIC VERIFICATION
# ==========================================

def certificate_view(request, cert_id):
    cert = get_object_or_404(Certificate, certificate_id=cert_id)
    verify_url = request.build_absolute_uri(f"{reverse('academy:verify_certificate')}?id={cert.certificate_id}")
    qr_code = _generate_qr_base64(verify_url)
    return render(
        request,
        "academy/certificate.html",
        {"cert": cert, "qr_code": qr_code, "verify_url": verify_url},
    )

def verify_certificate_view(request):
    query_id = request.GET.get("id", "").strip().upper()
    cert = None
    enrollment = None
    searched = bool(query_id)

    if query_id:
        cert = Certificate.objects.filter(certificate_id=query_id).select_related(
            "student__profile", "course", "internship_enrollment__track", "internship_enrollment__submission"
        ).first()
        if not cert:
            enrollment = InternshipEnrollment.objects.filter(intern_id=query_id).select_related(
                "student__profile", "track"
            ).first()

    return render(
        request,
        "academy/verify.html",
        {"query_id": query_id, "cert": cert, "enrollment": enrollment, "searched": searched},
    )