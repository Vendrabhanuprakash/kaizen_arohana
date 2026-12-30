import json
from pathlib import Path
from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction
from academy.models import Course, CourseSection, Lesson, QuizQuestion, InternshipTrack, WeeklyMilestone, InternshipDay, RedeemCode
from academy.internship_curriculum import TRACKS, WEEKS
from academy.foundation_courses import FOUNDATION_COURSES
from academy.internship_guides import build_guided_instructions
from academy.genai_internship_curriculum import GENAI_TRACKS, GENAI_WEEKS

PYTHON_SLUG = "complete-python-programming-course"
TEST_COURSE = "test-course"
TEST_TRACK = "test-internship-1w"


def build_genai_guided_instructions(title, assignment):
    return f"""TODAY'S OUTCOME
{assignment}

BEFORE YOU START
Review the current week's goal and open the same project repository selected in Week 0. Keep model API keys in environment variables and use only non-sensitive test data.

HOW TO COMPLETE IT
1. Build the smallest working version of {title.lower()} using clear functions and validated inputs.
2. Handle the normal case, an invalid or empty case, and an API/provider failure without exposing secrets.
3. Run the feature, inspect the result, fix the cause of errors, and add focused tests with external model calls mocked where appropriate.

VERIFY YOUR WORK
- Confirm the result is useful and supported by the supplied input or retrieved evidence.
- Check that secrets, uploaded private files and generated local data are not committed.
- Review git diff, run tests and make one descriptive commit.

EVIDENCE TO KEEP
- Changed source files committed to GitHub.
- Terminal output or screenshot showing the feature and one handled failure.
- A README note explaining what you built, how to run it, what you tested and its limitations.

COMPLETION CHECK
You can explain the request flow, reproduce the result from a clean start and show why the application does not blindly trust AI output."""

def create_course(data, *, test=False):
    course, _ = Course.objects.update_or_create(slug=data["slug"], defaults={
        "title": data["title"], "domain": data.get("domain", "General"),
        "short_description": data["short_description"], "estimated_hours": data.get("estimated_hours", 1),
        "is_published": True, "is_test": test,
    })
    for section_data in data["sections"]:
        section, _ = CourseSection.objects.update_or_create(course=course, order=section_data["order"], defaults={"title": section_data["title"]})
        for lesson in section_data["lessons"]:
            Lesson.objects.update_or_create(section=section, slug=lesson["slug"], defaults={
                "title": lesson["title"], "order": lesson["order"], "content_markdown": lesson["content_markdown"], "official_docs_url": lesson.get("official_docs_url", ""),
            })
        for question in section_data["questions"]:
            QuizQuestion.objects.update_or_create(section=section, question_text=question["question_text"], defaults={
                "option_a": question["option_a"], "option_b": question["option_b"], "option_c": question["option_c"], "option_d": question["option_d"], "correct_option": question["correct_option"],
            })
    # Do not delete lessons or questions in a build: student progress is linked to them.
    return course


class Command(BaseCommand):
    help = "Safely synchronize the initial Python course, project internships and staff-only test content."

    @transaction.atomic
    def handle(self, *args, **options):
        initial_rollout = not InternshipTrack.objects.filter(slug="python-full-stack-8w").exists()
        source = Path(settings.BASE_DIR) / "curriculum" / "courses" / "complete python course.json"
        data = json.loads(source.read_text(encoding="utf-8"))
        if data["slug"] != PYTHON_SLUG:
            raise ValueError("Unexpected Python course slug")
        data["title"] = "Python Course"
        python = create_course(data)
        create_course({"slug": TEST_COURSE, "title": "Test Course", "domain": "Staff testing",
            "short_description": "Two tiny lessons and a quiz to test the LMS. Not a public course.",
            "sections": [{"order": 1, "title": "Test section", "lessons": [
                {"slug": "test-first", "order": 1, "title": "Hello Python", "content_markdown": "Run `print('Hello')` locally. Confirm that the output is Hello."},
                {"slug": "test-second", "order": 2, "title": "Simple addition", "content_markdown": "Run `print(2 + 3)` locally. Confirm the output is 5."},
            ], "questions": [{"question_text": "What is 2 + 3?", "option_a": "3", "option_b": "5", "option_c": "7", "option_d": "9", "correct_option": "B"}]}],
        }, test=True)
        if initial_rollout:
            Course.objects.exclude(slug__in=[PYTHON_SLUG, TEST_COURSE]).update(is_published=False)
        for foundation in FOUNDATION_COURSES:
            create_course(foundation)
        keep = []
        for duration, week_keys in TRACKS.items():
            slug = f"python-full-stack-{duration}w"
            keep.append(slug)
            track, _ = InternshipTrack.objects.get_or_create(slug=slug, defaults={
                "title": "Python Full Stack", "duration_weeks": duration, "domain": "Full Stack Development",
                "overview": "Build a student opportunity tracker with Python, a responsive frontend, Django, databases, secure authentication, testing and deployment. Extend a single project each week.",
                "recommended_course": python, "is_active": True, "certificate_price_inr": {8: 50, 12: 100, 16: 150}[duration],
                "enrollment_price_inr": {8: 50, 12: 100, 16: 150}[duration],
            })
            for number, key in enumerate(week_keys, 1):
                title, goal, tasks, evidence = WEEKS[key]
                week, _ = WeeklyMilestone.objects.update_or_create(track=track, week_number=number, defaults={
                    "title": title, "objectives_markdown": goal, "deliverable_summary": evidence[:255],
                })
                for day, (name, instructions) in enumerate(tasks, 1):
                    guided = build_guided_instructions(key, day, name, instructions)
                    InternshipDay.objects.update_or_create(
                        milestone=week,
                        day_number=day,
                        defaults={"title": name, "instructions": guided, "is_submission": False},
                    )
                submission_guide = f"""WEEKLY SUBMISSION GOAL
Submit proof that this week's feature works and that you understand the code.

REQUIRED DELIVERABLE
{evidence}

HOW TO SUBMIT
1. Pull or open the latest local project and run all relevant checks/tests.
2. Remove secrets, local databases, virtual environments and unnecessary generated files.
3. Commit every intended change with a clear message and push it to your GitHub repository.
4. Update README with this week's feature, setup/run commands, test command and known limitation.
5. Open the repository in a private/incognito browser window to confirm the reviewer can access it.
6. Paste the repository URL and write a concise summary of what changed and how you verified it.

REVIEW CHECKLIST
- Required feature and evidence are present.
- The repository is reproducible from its README.
- Code is understandable, organized and owned by the enrolled student.
- Tests/checks pass and no credentials or personal data are committed.
- Reviewer feedback must be fixed and resubmitted before approval when changes are requested."""
                InternshipDay.objects.update_or_create(milestone=week, day_number=7, defaults={
                    "title": "Submit weekly project", "instructions": submission_guide,
                    "is_submission": True,
                })
        for duration, week_keys in GENAI_TRACKS.items():
            slug = f"generative-ai-{duration}w"
            keep.append(slug)
            track, _ = InternshipTrack.objects.update_or_create(slug=slug, defaults={
                "title": "Generative AI Application Development",
                "duration_weeks": duration,
                "domain": "Artificial Intelligence",
                "overview": "Build and deploy a responsible Generative AI product using Python, model APIs, prompt engineering, document question answering, RAG, evaluation and secure deployment. Extend one selected project every week.",
                "recommended_course": python,
                "is_active": True,
                "is_test": False,
                "certificate_price_inr": {8: 50, 12: 100, 16: 150}[duration],
                "enrollment_price_inr": {8: 50, 12: 100, 16: 150}[duration],
            })
            for number, key in enumerate(week_keys, 1):
                title, goal, tasks, evidence = GENAI_WEEKS[key]
                week, _ = WeeklyMilestone.objects.update_or_create(track=track, week_number=number, defaults={
                    "title": title,
                    "objectives_markdown": goal,
                    "deliverable_summary": evidence[:255],
                })
                for day, (name, instructions) in enumerate(tasks, 1):
                    InternshipDay.objects.update_or_create(
                        milestone=week,
                        day_number=day,
                        defaults={
                            "title": name,
                            "instructions": build_genai_guided_instructions(name, instructions),
                            "is_submission": False,
                        },
                    )
                InternshipDay.objects.update_or_create(milestone=week, day_number=7, defaults={
                    "title": "Submit weekly AI project",
                    "instructions": f"""WEEKLY SUBMISSION GOAL
Submit proof that this week's AI feature works, handles failure safely and is your own work.

REQUIRED DELIVERABLE
{evidence}

HOW TO SUBMIT
1. Run the application and relevant tests using non-sensitive sample data.
2. Remove API keys, uploads, local databases, virtual environments and generated private data.
3. Commit intended changes, push to GitHub and update the README with setup, tests, limitations and responsible-use notes.
4. Confirm the reviewer can access the repository, then submit its URL and a concise verification summary.

REVIEW CHECKLIST
- The required feature works and has clear failure/no-answer behaviour.
- AI output is validated rather than trusted or executed directly.
- The repository contains no secrets or personal documents.
- The work is reproducible and explained by the student.""",
                    "is_submission": True,
                })
        track, _ = InternshipTrack.objects.get_or_create(slug=TEST_TRACK, defaults={
            "title": "Test Internship", "domain": "Staff testing", "duration_weeks": 1,
            "overview": "Three small tasks for testing the daily workspace and weekly review.", "is_active": True, "is_test": True, "enrollment_price_inr": 50,
        })
        if not track.is_test:
            track.is_test = True
            track.save(update_fields=["is_test"])
        week, _ = WeeklyMilestone.objects.update_or_create(track=track, week_number=1, defaults={
            "title": "Workspace smoke test", "objectives_markdown": "Try daily completion, GitHub submission and admin review.",
            "deliverable_summary": "A small test repository and summary.",
        })
        for n, title, instructions, submit in [
            (1, "Start test", "Create a disposable test GitHub repository and README.", False),
            (2, "Make a test commit", "Add a tiny Python script and commit it.", False),
            (7, "Submit test", "Submit your test GitHub repository and a short summary.", True),
        ]:
            InternshipDay.objects.update_or_create(milestone=week, day_number=n, defaults={"title": title, "instructions": instructions, "is_submission": submit})
        RedeemCode.objects.get_or_create(code="TEST100", defaults={"discount_type": "PERCENT", "discount_value": 100, "test_only": True})
        RedeemCode.objects.get_or_create(code="TEST50", defaults={"discount_type": "PERCENT", "discount_value": 50, "test_only": True})
        keep.append(TEST_TRACK)
        if initial_rollout:
            InternshipTrack.objects.exclude(slug__in=keep).update(is_active=False)
        self.stdout.write(self.style.SUCCESS("Synced Python and foundation courses, Python Full Stack and Generative AI 8/12/16-week tracks, plus staff test content. Legacy records kept."))
