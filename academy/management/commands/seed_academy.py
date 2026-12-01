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
    help = "Seeds clean ASCII courses, sections, lessons, quizzes, and 4/8/14-week internship tracks."

    def handle(self, *args, **options):
        # =========================================================
        # COURSE 1: Python & Django Backend Engineering
        # =========================================================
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

        section, _ = CourseSection.objects.update_or_create(
            course=django_course,
            order=1,
            defaults={"title": "Data Modeling & ORM Architecture"},
        )

        lesson_1_md = "\n".join([
            "## Designing Normalized Schemas in Django",
            "",
            "Enforce referential integrity at the database layer using `ForeignKey` and `OneToOneField`.",
            "",
            "```python",
            "import uuid",
            "from django.conf import settings",
            "from django.db import models",
            "",
            "class ProjectSubmission(models.Model):",
            "    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)",
            "    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)",
            "    repo_url = models.URLField(max_length=300)",
            "```",
            "",
            "### Preventing N+1 Queries",
            "Use `select_related()` for single-valued foreign keys:",
            "",
            "```python",
            "submissions = ProjectSubmission.objects.select_related('student', 'student__profile').all()",
            "```",
        ])

        Lesson.objects.update_or_create(
            section=section,
            slug="relational-models-and-constraints",
            defaults={
                "title": "Relational Models, ForeignKeys & Integrity Constraints",
                "order": 1,
                "content_markdown": lesson_1_md,
                "official_docs_url": "https://docs.djangoproject.com/en/stable/topics/db/models/",
            },
        )

        lesson_2_md = "\n".join([
            "## Decoupling Side Effects with Signals",
            "",
            "Use `post_save` signals to provision a `StudentProfile` automatically on user creation.",
            "",
            "```python",
            "from django.contrib.auth.models import User",
            "from django.db.models.signals import post_save",
            "from django.dispatch import receiver",
            "from .models import StudentProfile",
            "",
            "@receiver(post_save, sender=User)",
            "def ensure_student_profile(sender, instance, created, **kwargs):",
            "    if created:",
            "        StudentProfile.objects.get_or_create(user=instance)",
            "```",
        ])

        Lesson.objects.update_or_create(
            section=section,
            slug="signals-and-lifecycle-hooks",
            defaults={
                "title": "Signals & Automated Profile Provisioning",
                "order": 2,
                "content_markdown": lesson_2_md,
                "official_docs_url": "https://docs.djangoproject.com/en/stable/topics/signals/",
            },
        )

        questions = [
            (
                "Which queryset method eliminates N+1 queries for ForeignKey relations?",
                "select_related()",
                "only()",
                "defer()",
                "values_list()",
                "A",
            ),
            (
                "Why is get_or_create() preferred inside post_save user profile signals?",
                "It disables database transactions",
                "It makes the handler idempotent and prevents duplicate IntegrityError",
                "It bypasses model validation",
                "It runs asynchronously",
                "B",
            ),
            (
                "What does on_delete=models.CASCADE do when a parent row is deleted?",
                "Sets the foreign key to NULL",
                "Raises ProtectedError",
                "Deletes dependent child records automatically",
                "Archives the row",
                "C",
            ),
        ]

        for q_text, a, b, c, d, ans in questions:
            QuizQuestion.objects.update_or_create(
                section=section,
                question_text=q_text,
                defaults={
                    "option_a": a,
                    "option_b": b,
                    "option_c": c,
                    "option_d": d,
                    "correct_option": ans,
                },
            )

        # =========================================================
        # COURSE 2: Applied Machine Learning & NLP Systems
        # =========================================================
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

        ml_sec, _ = CourseSection.objects.update_or_create(
            course=ml_course,
            order=1,
            defaults={"title": "Vector Representations & Semantic Similarity"},
        )

        ml_lesson_md = "\n".join([
            "## Lexical Matching with Scikit-Learn",
            "",
            "Term Frequency-Inverse Document Frequency (**TF-IDF**) highlights domain-specific keywords across text documents.",
            "",
            "```python",
            "from sklearn.feature_extraction.text import TfidfVectorizer",
            "from sklearn.metrics.pairwise import cosine_similarity",
            "",
            "docs = [",
            "    'Python Django REST API backend engineering and PostgreSQL',",
            "    'Machine learning NLP transformers and semantic embeddings',",
            "    'Django web development with Python and SQL databases',",
            "]",
            "",
            "vectorizer = TfidfVectorizer(stop_words='english', ngram_range=(1, 2))",
            "tfidf_matrix = vectorizer.fit_transform(docs)",
            "scores = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix).flatten()",
            "print(scores)",
            "```",
            "",
            "### Hybrid Retrieval",
            "Combine TF-IDF exact keyword matches with dense embeddings (`all-MiniLM-L6-v2`) for semantic recall.",
        ])

        Lesson.objects.update_or_create(
            section=ml_sec,
            slug="tfidf-and-cosine-similarity",
            defaults={
                "title": "TF-IDF Vectorization & Cosine Similarity",
                "order": 1,
                "content_markdown": ml_lesson_md,
                "official_docs_url": "https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html",
            },
        )

        ml_questions = [
            (
                "What range of values does cosine similarity produce for non-negative TF-IDF vectors?",
                "-1.0 to 0.0",
                "0.0 to 1.0",
                "0 to 100",
                "-infinity to +infinity",
                "B",
            ),
            (
                "What does ngram_range=(1, 2) allow TfidfVectorizer to capture?",
                "Only single characters",
                "Both single words (unigrams) and two-word phrases (bigrams)",
                "Sentence sentiment polarity",
                "Image pixel histograms",
                "B",
            ),
        ]

        for q_text, a, b, c, d, ans in ml_questions:
            QuizQuestion.objects.update_or_create(
                section=ml_sec,
                question_text=q_text,
                defaults={
                    "option_a": a,
                    "option_b": b,
                    "option_c": c,
                    "option_d": d,
                    "correct_option": ans,
                },
            )

        # =========================================================
        # INTERNSHIP TRACKS (4-Week, 8-Week, and 14-Week)
        # =========================================================
        tracks_data = [
            {
                "slug": "full-stack-django-4-week",
                "title": "Full-Stack Web Engineering Sprint (4 Weeks)",
                "domain": "Backend Engineering",
                "duration_weeks": 4,
                "recommended_course": django_course,
                "overview": "Rapid 4-week capstone internship: design, build, and deploy a full-stack database-backed web application.",
                "milestones": [
                    (1, "System Architecture & ER Schema", "Set up Git repo, virtual environment, and relational models.", "Normalized ER diagram and initial Django migrations pushed to GitHub."),
                    (2, "Authentication & Core CRUD Views", "Build user registration, login, and role-protected CRUD views.", "Working auth flow and validated forms with CSRF protection."),
                    (3, "UI Polish & Edge-Case Testing", "Implement responsive templates, empty states, and query optimization.", "Clean responsive UI and zero N+1 query bottlenecks."),
                    (4, "Cloud Deployment & Capstone Defense", "Deploy live on Render and record a 3-minute technical demo.", "Live production URL, public GitHub repo, and walkthrough video link."),
                ],
            },
            {
                "slug": "applied-ai-recommender-8-week",
                "title": "Applied AI & Recommender Systems Internship (8 Weeks)",
                "domain": "AI & ML",
                "duration_weeks": 8,
                "recommended_course": ml_course,
                "overview": "8-week applied machine learning internship focused on building and deploying an NLP & Hybrid Recommender web app.",
                "milestones": [
                    (1, "Dataset Ingestion & Exploratory Analysis", "Clean text metadata, remove duplicates, and compute baseline stats.", "Cleaned dataset and exploratory analysis notebook."),
                    (2, "Content-Based Filtering (TF-IDF)", "Build sparse vector indices and evaluate top-K lexical similarity.", "TF-IDF similarity module with unit tests."),
                    (3, "Semantic Embeddings Pipeline", "Integrate CPU-friendly MiniLM sentence embeddings for semantic retrieval.", "Cached embedding index and semantic search function."),
                    (4, "Sentiment & Context Scoring", "Add review sentiment polarity and user-intent context weighting.", "Context and sentiment scoring module."),
                    (5, "Hybrid Score Fusion & Evaluation", "Combine signals via weighted fusion and measure Precision@K and Recall@K.", "Evaluation report comparing hybrid vs single-model baselines."),
                    (6, "REST API & Backend Integration", "Wrap the inference pipeline into a low-latency Flask or Django web service.", "Functional recommendation API endpoint."),
                    (7, "Interactive Frontend & Explainability", "Display why each item was ranked with transparent score breakdowns.", "Interactive search and explainable results UI."),
                    (8, "Production Hosting & Technical Demo", "Deploy live app, document README, and record walkthrough video.", "Live deployed URL, documented GitHub repo, and walkthrough video."),
                ],
            },
            {
                "slug": "enterprise-software-engineering-14-week",
                "title": "Enterprise Cloud & Full-Stack Engineering (14 Weeks)",
                "domain": "Data & Cloud",
                "duration_weeks": 14,
                "recommended_course": django_course,
                "overview": "Comprehensive 14-week semester-grade internship covering backend architecture, containerization, CI/CD, and observability.",
                "milestones": [
                    (1, "Requirements & System Design Document", "Draft architecture diagram, API contract, and database schema.", "System architecture README and ER diagram."),
                    (2, "Core Data Layer & Migrations", "Implement models, custom managers, and database indexes.", "Tested data models and migration history."),
                    (3, "OAuth2 & Session Security", "Configure social login, CSRF hardening, and role permissions.", "OAuth2 login flow and permission decorators."),
                    (4, "Service Layer & Business Logic", "Refactor views into clean, testable service functions.", "Decoupled service layer module."),
                    (5, "RESTful Endpoints & Pagination", "Build JSON endpoints with filtering, search, and pagination.", "Paginated search and filter endpoints."),
                    (6, "Caching & Query Optimization", "Eliminate N+1 queries and benchmark response latency.", "Query benchmark report using select_related/prefetch_related."),
                    (7, "Mid-Term Code Review & Refactoring", "Audit repository structure, docstrings, and environment secrets.", "Clean mid-term release tag on GitHub."),
                    (8, "Docker Containerization", "Write multi-stage Dockerfile and docker-compose local stack.", "Working Dockerfile and docker-compose.yml."),
                    (9, "Automated Unit & Integration Tests", "Write pytest or Django TestCase suites covering critical flows.", "Automated test suite with passing CI checks."),
                    (10, "CI/CD Pipeline Automation", "Configure GitHub Actions to run linting and tests on every push.", "Green GitHub Actions workflow file."),
                    (11, "Static Asset & Storage Hardening", "Configure WhiteNoise, media handling, and production headers.", "Production-ready settings.py configuration."),
                    (12, "Load Testing & Error Monitoring", "Test concurrent user traffic and configure structured logging.", "Load test summary and logging configuration."),
                    (13, "Technical Documentation & README", "Write setup guides, architecture notes, and API examples.", "Comprehensive project documentation."),
                    (14, "Final Capstone Launch & Verification", "Submit live production URL, GitHub repo, and full walkthrough demo.", "Final capstone submission links for verification."),
                ],
            },
        ]

        for t_data in tracks_data:
            track, _ = InternshipTrack.objects.update_or_create(
                slug=t_data["slug"],
                defaults={
                    "title": t_data["title"],
                    "domain": t_data["domain"],
                    "duration_weeks": t_data["duration_weeks"],
                    "recommended_course": t_data["recommended_course"],
                    "overview": t_data["overview"],
                    "is_active": True,
                },
            )
            for week_num, m_title, m_obj, m_deliv in t_data["milestones"]:
                WeeklyMilestone.objects.update_or_create(
                    track=track,
                    week_number=week_num,
                    defaults={
                        "title": m_title,
                        "objectives_markdown": m_obj,
                        "deliverable_summary": m_deliv,
                    },
                )

        self.stdout.write(
            self.style.SUCCESS("Seeded 2 full courses, quizzes, and 4/8/14-week internship tracks!")
        )
