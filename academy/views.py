import base64
from io import BytesIO
import markdown
import qrcode
import zipfile
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q, F
from django.shortcuts import get_object_or_404, redirect, render
from django.db import transaction
from django.core.cache import cache
from django.http import Http404, HttpResponse
from django.utils import timezone
from django.conf import settings
from django.urls import reverse
from accounts.models import StudentProfile
from .forms import CapstoneSubmissionForm, MentorQuestionForm, WeeklySubmissionForm
from .models import (
    CapstoneSubmission,
    Certificate,
    Course,
    CourseSection,
    InternshipEnrollment,
    InternshipTrack,
    InternshipDay,
    InternshipDayProgress,
    InternshipTaskStatus,
    MentorQuestion,
    WeeklySubmission,
    Lesson,
    LessonProgress,
    LessonPractice,
    SectionQuizAttempt,
)
import json
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .course_journey import PROJECTS, get_activity, check_answer
from .course_sandbox import sandbox_configured, execute_external, query_sample_database
from .internship_curriculum import TRACKS
from .genai_internship_curriculum import GENAI_TRACKS
from .internship_guides import GUIDES
from .internship_journey import activity_for, check_activity, daily_brief
from .internship_beginner_support import (
    PROJECT_CHOICES,
    project_choices_for,
    READINESS_QUESTIONS,
    RUBRIC,
    knowledge_answers,
    knowledge_check_for,
    lesson_support,
    readiness_score,
    starter_files,
)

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
        defaults={"price_inr": 50 if course.is_test else 0},
    )
    return cert


# ==========================================
# PUBLIC LANDING & DASHBOARD
# ==========================================

def visible_courses(user):
    courses = Course.objects.filter(is_published=True)
    return courses if user.is_staff else courses.filter(is_test=False)


def visible_tracks(user):
    tracks = InternshipTrack.objects.filter(is_active=True)
    return tracks if user.is_staff else tracks.filter(is_test=False)


def accessible_course(user, slug):
    courses = Course.objects.filter(Q(is_published=True) | Q(sections__lessons__lessonprogress__student=user)).distinct()
    if not user.is_staff:
        courses = courses.filter(is_test=False)
    return get_object_or_404(courses, slug=slug)


def home_view(request):
    public_courses = Course.objects.filter(is_published=True, is_test=False).order_by("title")
    featured_courses = list(public_courses[:6])
    tracks = list(InternshipTrack.objects.filter(
        is_active=True, is_test=False, slug__in=sum(PUBLIC_PROGRAMS.values(), ())
    ).order_by("duration_weeks"))
    programs = []
    for program_slug, slugs in PUBLIC_PROGRAMS.items():
        options = [track for track in tracks if track.slug in slugs]
        if options:
            programs.append({
                "slug": program_slug,
                "summary": options[0],
                "durations": [track.duration_weeks for track in options],
                "min_price": min(track.enrollment_price_inr for track in options),
                "is_genai": program_slug == "generative-ai",
            })
    return render(
        request,
        "academy/home.html",
        {
            "featured_courses": featured_courses,
            "total_courses": public_courses.count(),
            "programs": programs[:6],
            "total_programs": len(programs),
        },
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
    for course in Course.objects.filter(Q(is_published=True) | Q(sections__lessons__lessonprogress__student=request.user)).distinct().prefetch_related("sections__lessons"):
        if course.is_test and not request.user.is_staff:
            continue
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

    courses = visible_courses(request.user).prefetch_related("sections__lessons")
    domains = (
        visible_courses(request.user)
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
    course = accessible_course(request.user, course_slug)
    sections = course.sections.prefetch_related("lessons", "questions")
    completed = set(LessonProgress.objects.filter(student=request.user, lesson__section__course=course).values_list("lesson_id", flat=True))
    passed = set(SectionQuizAttempt.objects.filter(student=request.user, section__course=course, passed=True).values_list("section_id", flat=True))
    last_lesson = None
    for section in sections:
        for lesson in section.lessons.all():
            last_lesson = lesson
            if lesson.id not in completed:
                return redirect("academy:lesson_detail", course_slug=course.slug, lesson_slug=lesson.slug)
        if section.questions.exists() and section.id not in passed:
            return redirect("academy:section_quiz", course_slug=course.slug, section_id=section.id)
    if last_lesson:
        return redirect("academy:lesson_detail", course_slug=course.slug, lesson_slug=last_lesson.slug)
    return render(request, "academy/course_empty.html", {"course": course})


@login_required
def lesson_detail_view(request, course_slug, lesson_slug):
    course = accessible_course(request.user, course_slug)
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

    activity = get_activity(course.slug, lesson.slug)
    project = PROJECTS.get(course.slug)
    practice_result = None
    selected_answer = None
    if activity and request.method == "POST" and "check_practice" in request.POST:
        selected_answer = (request.POST.getlist("order_answer") if activity["kind"] == "order"
                           else request.POST.get("answer", "")[:500])
        correct = check_answer(activity, selected_answer)
        with transaction.atomic():
            result, _ = LessonPractice.objects.get_or_create(student=request.user, lesson=lesson)
            updates = {"attempts": F("attempts") + 1, "updated_at": timezone.now()}
            if correct:
                updates["passed"] = True
            LessonPractice.objects.filter(pk=result.pk).update(**updates)
            result.refresh_from_db()
        practice_result = {"correct": correct, "passed": result.passed,
                           "message": activity["feedback"] if correct else "Not quite. Open the hint and try again."}
        if request.headers.get("Accept") == "application/json":
            return JsonResponse(practice_result)

    practice_ids = set(LessonPractice.objects.filter(student=request.user, lesson__section__course=course, passed=True).values_list("lesson_id", flat=True))
    practice_count = sum(1 for item in ordered_lessons if get_activity(course.slug, item.slug))
    completed_ids = set()
    passed_section_ids = set()
    if request.user.is_authenticated:
        if request.method == "POST" and "mark_complete" in request.POST and "check_practice" not in request.POST:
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
            "activity": activity,
            "project": project,
            "project_stage": project[2][lesson.section.order - 1] if project and 0 < lesson.section.order <= len(project[2]) else "",
            "current_index": current_idx + 1,
            "lesson_count": total_lessons,
            "practice_passed": lesson.id in practice_ids,
            "practice_done": len(practice_ids),
            "practice_count": practice_count,
            "practice_result": practice_result,
            "selected_answer": selected_answer,
            "sandbox_configured": sandbox_configured(),
            "sql_lab": course.slug == "sql-data-foundations",
            "code_language": "java" if course.slug == "java-foundations" else "python" if course.slug in ("complete-python-programming-course", "data-analysis-foundations") else "",

        },
    )


@login_required
def section_quiz_view(request, course_slug, section_id):
    course = accessible_course(request.user, course_slug)
    section = get_object_or_404(CourseSection, id=section_id, course=course)
    questions = section.questions.all()

    sections_list = list(course.sections.prefetch_related("lessons").all())
    sec_idx = sections_list.index(section)
    next_section = sections_list[sec_idx + 1] if sec_idx + 1 < len(sections_list) else None
    next_section_first_lesson = next_section.lessons.first() if next_section else None

    missed_question_ids = set()
    if request.method == "POST" and questions.exists():
        missed_question_ids = {q.id for q in questions if request.POST.get(f"question_{q.id}") != q.correct_option}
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
            "missed_question_ids": missed_question_ids,
        },
    )

@login_required
@require_POST
def run_code_view(request):
    try:
        data = json.loads(request.body)
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"status": "error", "error": "Invalid request."}, status=400)
    if not isinstance(data, dict):
        return JsonResponse({"status": "error", "error": "Invalid request."}, status=400)
    language = data.get("language", "python")
    code, stdin = data.get("code", ""), data.get("stdin", "")
    if not isinstance(code, str) or not isinstance(stdin, str) or not code.strip() or len(code) > 8000 or len(stdin) > 2000:
        return JsonResponse({"status": "error", "error": "Enter a program of up to 8,000 characters and input of up to 2,000 characters."}, status=400)
    if language == "sql":
        return JsonResponse(query_sample_database(code))
    if language not in ("python", "java"):
        return JsonResponse({"status": "error", "error": "This language is not supported."}, status=400)
    if not sandbox_configured():
        return JsonResponse({"status": "error", "output": "", "error": "Live execution needs an external Judge0 or Piston sandbox. Run the example locally."}, status=503)
    # Best-effort per-user throttle; external provider must independently enforce resource limits.
    key = f"course-sandbox-cooldown:{request.user.pk}"
    if not cache.add(key, True, timeout=5):
        return JsonResponse({"status": "error", "error": "Wait a few seconds before running again."}, status=429)
    try:
        return JsonResponse(execute_external(language, code, stdin))
    except (ValueError, TypeError, KeyError, OSError):
        return JsonResponse({"status": "error", "error": "External sandbox unavailable. Try again later."}, status=502)


# ==========================================
# INTERNSHIPS (EduSkills-Style Weekly Roadmap)
# ==========================================

PUBLIC_PROGRAMS = {
    "python-full-stack": ("python-full-stack-8w", "python-full-stack-12w", "python-full-stack-16w"),
    "generative-ai": ("generative-ai-8w", "generative-ai-12w", "generative-ai-16w"),
}


def internship_list_view(request):
    public_tracks = InternshipTrack.objects.filter(
        is_active=True, is_test=False, slug__in=sum(PUBLIC_PROGRAMS.values(), ())
    ).order_by("title", "duration_weeks")
    programs = []
    for program_slug, slugs in PUBLIC_PROGRAMS.items():
        options = list(public_tracks.filter(slug__in=slugs))
        if options:
            programs.append({
                "slug": program_slug,
                "summary": options[0],
                "durations": [item.duration_weeks for item in options],
                "min_price": min(item.enrollment_price_inr for item in options),
                "is_genai": program_slug == "generative-ai",
            })
    test_tracks = visible_tracks(request.user).filter(is_test=True) if request.user.is_staff else InternshipTrack.objects.none()
    enrolled_ids = set(InternshipEnrollment.objects.filter(student=request.user).values_list("track_id", flat=True)) if request.user.is_authenticated else set()
    return render(request, "academy/internship_list.html", {
        "programs": programs,
        "test_tracks": test_tracks,
        "user_enrolled_ids": enrolled_ids,
    })


@login_required
def internship_apply_view(request, program):
    slugs = PUBLIC_PROGRAMS.get(program)
    if not slugs:
        raise Http404
    tracks = InternshipTrack.objects.filter(is_active=True, is_test=False, slug__in=slugs).order_by("duration_weeks")
    enrolled_ids = set(InternshipEnrollment.objects.filter(student=request.user, track__in=tracks).values_list("track_id", flat=True))
    return render(request, "academy/internship_apply.html", {
        "tracks": tracks,
        "program": tracks.first(),
        "is_genai": program == "generative-ai",
        "user_enrolled_ids": enrolled_ids,
    })


@login_required
@require_POST
def internship_enroll_view(request, slug):
    track = get_object_or_404(visible_tracks(request.user), slug=slug)
    profile, _ = StudentProfile.objects.get_or_create(
        user=request.user,
        defaults={"full_name": request.user.get_full_name() or request.user.username},
    )
    if not profile.is_internship_ready():
        messages.warning(
            request,
            "Complete your Full Name, College Name, Roll Number, and Branch first so they appear on your Offer Letter.",
        )
        return redirect(f"{reverse('accounts:profile')}?next={reverse('academy:internship_checkout', args=[track.slug]) if not track.is_test else reverse('academy:internship_list')}")

    if InternshipEnrollment.objects.filter(student=request.user, track=track).exists():
        return redirect("academy:internship_workspace", slug=track.slug)
    if not track.is_test:
        return redirect("academy:internship_checkout", slug=track.slug)

    # Staff can still exercise the tiny sample without a gateway.
    enrollment, created = InternshipEnrollment.objects.get_or_create(
        student=request.user,
        track=track,
        defaults={"certificate_price_inr": 0},
    )
    if created:
        messages.success(request, f"Enrolled in {track.title}! Offer Letter ID: {enrollment.intern_id}")
    return redirect("academy:internship_workspace", slug=track.slug)


def internship_completion(enrollment):
    days = InternshipDay.objects.filter(milestone__track=enrollment.track)
    study_ids = set(days.filter(is_submission=False).values_list("pk", flat=True))
    completed = set(enrollment.day_progress.values_list("day_id", flat=True))
    required_weeks = set(days.filter(is_submission=True).values_list("milestone_id", flat=True))
    approved = set(enrollment.weekly_submissions.filter(status="APPROVED").values_list("milestone_id", flat=True))
    return bool(study_ids and required_weeks and study_ids <= completed and required_weeks <= approved)


def _week_key(track, milestone):
    track_map = GENAI_TRACKS if track.slug.startswith("generative-ai-") else TRACKS
    keys = track_map.get(track.duration_weeks, [])
    index = milestone.week_number - 1
    return keys[index] if 0 <= index < len(keys) else None


@login_required
def internship_starter_kit_view(request, slug):
    track = get_object_or_404(InternshipTrack, slug=slug)
    enrollment = get_object_or_404(InternshipEnrollment, student=request.user, track=track)
    choices = project_choices_for(track)
    if not enrollment.project_choice or enrollment.project_choice not in choices:
        messages.warning(request, "Choose your internship project before downloading the starter kit.")
        return redirect("academy:internship_workspace", slug=slug)
    memory = BytesIO()
    with zipfile.ZipFile(memory, "w", zipfile.ZIP_DEFLATED) as archive:
        for filename, body in starter_files(enrollment.project_choice, choices).items():
            archive.writestr(filename, body)
    response = HttpResponse(memory.getvalue(), content_type="application/zip")
    response["Content-Disposition"] = f'attachment; filename="{slug}-{enrollment.project_choice.lower()}-starter.zip"'
    return response


@login_required
def internship_workspace_view(request, slug):
    track = get_object_or_404(InternshipTrack, slug=slug)
    if track.is_test and not request.user.is_staff:
        raise Http404
    enrollment = get_object_or_404(InternshipEnrollment, student=request.user, track=track)
    project_choices = project_choices_for(track)
    milestones = list(track.milestones.prefetch_related("days"))
    days = [day for week in milestones for day in week.days.all()]
    completed_ids = set(enrollment.day_progress.values_list("day_id", flat=True))
    submissions = {item.milestone_id: item for item in enrollment.weekly_submissions.all()}
    approved_ids = {
        day.id for day in days
        if day.is_submission and day.milestone_id in submissions
        and submissions[day.milestone_id].status == "APPROVED"
    }
    done_ids = completed_ids | approved_ids
    task_statuses = {
        item.day_id: item
        for item in enrollment.task_statuses.select_related("day")
    }
    existing_submission = CapstoneSubmission.objects.filter(enrollment=enrollment).first()
    issued_certificate = Certificate.objects.filter(internship_enrollment=enrollment).first()
    eligible = internship_completion(enrollment) if days else True
    locked = enrollment.status in {"COMPLETED", "SUBMITTED"}
    selected = next((day for day in days if str(day.id) == request.GET.get("day")), None)
    pending_ids = {day.id for day in days if day.is_submission
                   and day.milestone_id in submissions
                   and submissions[day.milestone_id].status == "SUBMITTED"}
    resume_day = next((day for day in days if day.id not in done_ids | pending_ids),
                      next((day for day in days if day.id in pending_ids), days[-1] if days else None))
    if selected is None:
        selected = resume_day
    weekly_form = None
    form = CapstoneSubmissionForm(instance=existing_submission)
    mentor_form = MentorQuestionForm()

    if request.method == "POST":
        action = request.POST.get("action")
        if locked and action != "mentor_question":
            messages.warning(request, "Your capstone is under review or completed.")
            return redirect("academy:internship_workspace", slug=slug)

        if action == "mentor_question":
            mentor_form = MentorQuestionForm(request.POST)
            if mentor_form.is_valid():
                item = mentor_form.save(commit=False)
                item.enrollment = enrollment
                item.day = selected
                item.save()
                messages.success(request, "Your question was sent to the mentor review queue.")
                return redirect(f"{reverse('academy:internship_workspace', args=[slug])}?day={selected.id}#mentor-support" if selected else f"{reverse('academy:internship_workspace', args=[slug])}#mentor-support")

        if action == "readiness":
            enrollment.readiness_score = readiness_score(request.POST)
            enrollment.readiness_completed_at = timezone.now()
            enrollment.save(update_fields=["readiness_score", "readiness_completed_at"])
            if enrollment.readiness_score >= 4:
                messages.success(request, "Readiness check completed. You are ready to begin.")
            else:
                messages.info(request, "Readiness check completed. Start with Week 0 and the recommended Python course.")
            return redirect("academy:internship_workspace", slug=slug)

        if action == "choose_project":
            choice = request.POST.get("project_choice", "")
            if choice not in project_choices:
                messages.warning(request, "Choose a valid project.")
            elif enrollment.project_choice:
                if choice == enrollment.project_choice:
                    messages.info(request, "This project is already selected and locked.")
                else:
                    messages.warning(request, "Your project is locked after selection. Contact staff only if a correction is required.")
            else:
                enrollment.project_choice = choice
                if enrollment.readiness_completed_at:
                    enrollment.orientation_completed_at = timezone.now()
                enrollment.save(update_fields=["project_choice", "orientation_completed_at"])
                messages.success(request, f"Project selected: {project_choices[choice]['title']}.")
            return redirect("academy:internship_workspace", slug=slug)

        if action in {"stage", "knowledge_check", "complete_day", "submit_week"}:
            day_id = request.POST.get("day", "")
            if not day_id.isdigit():
                raise Http404
            day = get_object_or_404(InternshipDay, pk=day_id, milestone__track=track)
            selected = day
            orientation_complete = bool(enrollment.readiness_completed_at and enrollment.project_choice)
            if not orientation_complete and not day.is_submission:
                messages.warning(request, "Complete the readiness check and choose a project in Week 0 first.")
                return redirect(f"{reverse('academy:internship_workspace', args=[slug])}?day={day.id}#lesson")

            status, _ = InternshipTaskStatus.objects.get_or_create(enrollment=enrollment, day=day)
            task_statuses[day.id] = status

            if action == "stage" and not day.is_submission:
                stage = request.POST.get("stage", "")
                if stage in dict(InternshipTaskStatus.STAGE_CHOICES):
                    status.stage = stage
                    status.save(update_fields=["stage", "updated_at"])
                    messages.success(request, f"Task stage updated to {status.get_stage_display()}.")
                return redirect(f"{reverse('academy:internship_workspace', args=[slug])}?day={day.id}#lesson")

            week_key = _week_key(track, day.milestone)
            if action == "knowledge_check" and not day.is_submission and week_key:
                activity = activity_for(week_key, day.day_number)
                if activity:
                    passed = check_activity(activity, request.POST)
                else:
                    answers = knowledge_answers(week_key)
                    passed = bool(answers) and all(request.POST.get(key) == value for key, value in answers.items())
                if passed:
                    status.knowledge_checked = True
                    if status.stage == "LEARNING":
                        status.stage = "BUILDING"
                    status.save(update_fields=["knowledge_checked", "stage", "updated_at"])
                    message = "Checkpoint passed. Apply this idea to your project."
                else:
                    message = "Not quite. Review today's guide and try again."
                if request.headers.get("Accept") == "application/json":
                    return JsonResponse({"correct": passed, "message": message,
                                         "feedback": activity["feedback"] if passed and activity else ""})
                (messages.success if passed else messages.warning)(request, message)
                return redirect(f"{reverse('academy:internship_workspace', args=[slug])}?day={day.id}#lesson")

            previous = set(
                day.milestone.days.filter(is_submission=False, day_number__lt=day.day_number)
                .values_list("pk", flat=True)
            )
            if not previous <= completed_ids:
                messages.warning(request, "Complete the earlier tasks in this week first.")
            elif action == "complete_day" and not day.is_submission:
                if not status.knowledge_checked:
                    messages.warning(request, "Pass the knowledge check before completing this task.")
                else:
                    InternshipDayProgress.objects.get_or_create(enrollment=enrollment, day=day)
                    messages.success(request, "Daily task completed.")
                    next_index = days.index(day) + 1
                    destination = days[next_index] if next_index < len(days) else day
                    return redirect(f"{reverse('academy:internship_workspace', args=[slug])}?day={destination.id}#lesson")
            elif action == "submit_week" and day.is_submission:
                existing = submissions.get(day.milestone_id)
                if existing and existing.status in {"APPROVED", "SUBMITTED"}:
                    messages.warning(request, "This submission has already been sent for review.")
                else:
                    weekly_form = WeeklySubmissionForm(request.POST, instance=existing)
                    if weekly_form.is_valid():
                        item = weekly_form.save(commit=False)
                        item.enrollment = enrollment
                        item.milestone = day.milestone
                        item.status = "SUBMITTED"
                        item.save()
                        messages.success(request, "Weekly project submitted for rubric-based review.")
                        return redirect(f"{reverse('academy:internship_workspace', args=[slug])}?day={day.id}#lesson")

        elif action == "capstone":
            if not eligible:
                messages.warning(request, "Complete all days and get weekly submissions approved before submitting your capstone.")
            else:
                form = CapstoneSubmissionForm(request.POST, instance=existing_submission)
                if form.is_valid():
                    with transaction.atomic():
                        submission = form.save(commit=False)
                        submission.enrollment = enrollment
                        submission.save()
                        enrollment.status = "SUBMITTED"
                        enrollment.save(update_fields=["status"])
                    messages.success(request, "Capstone submitted for review.")
                    return redirect("academy:internship_workspace", slug=slug)

    selected_submission = submissions.get(selected.milestone_id) if selected else None
    if selected and selected.is_submission and weekly_form is None:
        weekly_form = WeeklySubmissionForm(instance=selected_submission)

    current_status = task_statuses.get(selected.id) if selected else None
    week_key = _week_key(track, selected.milestone) if selected else None
    support = None
    knowledge_check = []
    daily_activity = None
    brief = None
    if selected and not selected.is_submission and week_key:
        assignment = selected.instructions.split("\n\n", 1)[0].replace("TODAY'S OUTCOME\n", "")
        methods = GUIDES.get(week_key, {}).get("methods") or [
            "Build the smallest working version|Handle invalid input and provider failure|Test, document and commit the verified result"
        ] * 6
        support = lesson_support(week_key, selected.day_number, assignment, methods)
        daily_activity = activity_for(week_key, selected.day_number)
        brief = daily_brief(week_key, selected.day_number, project_choices.get(enrollment.project_choice))
        if not daily_activity:
            knowledge_check = knowledge_check_for(week_key)

    weeks = [{
        "milestone": week,
        "days": list(week.days.all()),
        "completed": sum(day.id in done_ids for day in week.days.all()),
        "count": len(week.days.all()),
    } for week in milestones]
    orientation_complete = bool(enrollment.readiness_completed_at and enrollment.project_choice)
    selected_index = days.index(selected) if selected in days else -1
    previous_day = days[selected_index - 1] if selected_index > 0 else None
    next_day = days[selected_index + 1] if 0 <= selected_index < len(days) - 1 else None

    return render(request, "academy/internship_workspace.html", {
        "track": track,
        "enrollment": enrollment,
        "milestones": milestones,
        "weeks": weeks,
        "selected_day": selected,
        "previous_day": previous_day,
        "next_day": next_day,
        "done_ids": done_ids,
        "weekly_form": weekly_form,
        "selected_submission": selected_submission,
        "form": form,
        "existing_submission": existing_submission,
        "issued_certificate": issued_certificate,
        "eligible": eligible,
        "locked": locked,
        "completed_count": len(done_ids),
        "total_count": len(days),
        "progress": round(100 * len(done_ids) / len(days)) if days else 0,
        "readiness_questions": READINESS_QUESTIONS,
        "project_choices": project_choices,
        "orientation_complete": orientation_complete,
        "selected_project": project_choices.get(enrollment.project_choice),
        "current_task_status": current_status,
        "task_statuses": task_statuses,
        "stage_choices": InternshipTaskStatus.STAGE_CHOICES,
        "lesson_support": support,
        "knowledge_check": knowledge_check,
        "daily_activity": daily_activity,
        "daily_brief": brief,
        "resume_day": resume_day,
        "rubric": RUBRIC,
        "mentor_form": mentor_form,
        "mentor_questions": enrollment.mentor_questions.select_related("day")[:5],
    })


@login_required
def offer_letter_view(request, slug):
    track = get_object_or_404(InternshipTrack, slug=slug)
    if track.is_test and not request.user.is_staff:
        raise Http404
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

@login_required
def certificate_view(request, cert_id):
    cert = get_object_or_404(Certificate, certificate_id=cert_id, student=request.user)
    if ((cert.course and cert.course.is_test) or (cert.internship_enrollment and cert.internship_enrollment.track.is_test)) and not request.user.is_staff:
        raise Http404
    from .payments import certificate_unlocked
    if not certificate_unlocked(cert):
        return redirect("academy:certificate_checkout", cert_id=cert.certificate_id)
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
        from .payments import certificate_unlocked
        if cert and not certificate_unlocked(cert):
            cert = None
        if cert and ((cert.course and cert.course.is_test) or (cert.internship_enrollment and cert.internship_enrollment.track.is_test)) and not request.user.is_staff:
            cert = None
        if not cert:
            enrollment = InternshipEnrollment.objects.filter(intern_id=query_id, track__is_test=False).select_related(
                "student__profile", "track"
            ).first()

    return render(
        request,
        "academy/verify.html",
        {"query_id": query_id, "cert": cert, "enrollment": enrollment, "searched": searched},
    )


