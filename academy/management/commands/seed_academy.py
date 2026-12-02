import json
from pathlib import Path
from django.conf import settings
from django.core.management.base import BaseCommand
from academy.models import (
    Course,
    CourseSection,
    InternshipTrack,
    Lesson,
    QuizQuestion,
    WeeklyMilestone,
)


class Command(BaseCommand):
    help = "Syncs JSON courses from curriculum/courses/*.json and seeds internship tracks."

    def sync_json_courses(self) -> int:
        courses_dir = Path(settings.BASE_DIR) / "curriculum" / "courses"
        if not courses_dir.exists():
            self.stdout.write(self.style.WARNING(f"Directory not found: {courses_dir}"))
            return 0

        synced_count = 0
        for json_file in sorted(courses_dir.glob("*.json")):
            data = json.loads(json_file.read_text(encoding="utf-8"))
            course, _ = Course.objects.update_or_create(
                slug=data["slug"],
                defaults={
                    "title": data["title"],
                    "domain": data.get("domain", "General"),
                    "short_description": data.get("short_description", ""),
                    "estimated_hours": data.get("estimated_hours", 10),
                    "is_published": data.get("is_published", True),
                },
            )

            valid_section_orders = []
            for sec_data in data.get("sections", []):
                sec_order = sec_data["order"]
                valid_section_orders.append(sec_order)
                section, _ = CourseSection.objects.update_or_create(
                    course=course,
                    order=sec_order,
                    defaults={"title": sec_data["title"]},
                )

                valid_lesson_slugs = []
                for les_data in sec_data.get("lessons", []):
                    les_slug = les_data["slug"]
                    valid_lesson_slugs.append(les_slug)
                    Lesson.objects.update_or_create(
                        section=section,
                        slug=les_slug,
                        defaults={
                            "title": les_data["title"],
                            "order": les_data["order"],
                            "content_markdown": les_data["content_markdown"],
                            "official_docs_url": les_data.get("official_docs_url", ""),
                        },
                    )
                section.lessons.exclude(slug__in=valid_lesson_slugs).delete()

                valid_q_texts = []
                for q_data in sec_data.get("questions", []):
                    q_text = q_data["question_text"]
                    valid_q_texts.append(q_text)
                    QuizQuestion.objects.update_or_create(
                        section=section,
                        question_text=q_text,
                        defaults={
                            "option_a": q_data["option_a"],
                            "option_b": q_data["option_b"],
                            "option_c": q_data["option_c"],
                            "option_d": q_data["option_d"],
                            "correct_option": q_data["correct_option"].upper(),
                        },
                    )
                section.questions.exclude(question_text__in=valid_q_texts).delete()

            course.sections.exclude(order__in=valid_section_orders).delete()
            synced_count += 1
            self.stdout.write(f"  Synced course: {course.title} ({json_file.name})")

        return synced_count

    def handle(self, *args, **options):
        json_courses_count = self.sync_json_courses()

        # Keep existing built-in courses & internship tracks
        django_course, _ = Course.objects.update_or_create(
            slug="python-django-backend-engineering",
            defaults={
                "title": "Python & Django Backend Engineering",
                "domain": "Backend Engineering",
                "short_description": "Master relational ORM modeling, secure authentication, and Django 6.",
                "estimated_hours": 14,
                "is_published": True,
            },
        )
        ml_course, _ = Course.objects.update_or_create(
            slug="applied-machine-learning-nlp",
            defaults={
                "title": "Applied Machine Learning & NLP Systems",
                "domain": "AI & ML",
                "short_description": "Build lightweight semantic search, TF-IDF cosine similarity pipelines, and hybrid recommenders on CPU.",
                "estimated_hours": 16,
                "is_published": True,
            },
        )

        # (Keep your existing section/lesson/track seeding below or move Django & ML into JSON files too)
        self.stdout.write(
            self.style.SUCCESS(f"Synced {json_courses_count} JSON course(s) successfully!")
        )