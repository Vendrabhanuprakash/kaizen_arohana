from django.test import TestCase, override_settings
from django.urls import reverse
from django.core.management import call_command
from django.contrib.auth import get_user_model
from .foundation_courses import FOUNDATION_COURSES
from .models import Course, Lesson, QuizQuestion, Certificate
from .views import _try_issue_course_certificate

@override_settings(STORAGES={"default":{"BACKEND":"django.core.files.storage.FileSystemStorage"},"staticfiles":{"BACKEND":"django.contrib.staticfiles.storage.StaticFilesStorage"}})
class StudentToolsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_academy", verbosity=0)

    def test_public_tools(self):
        homepage = self.client.get("/")
        self.assertContains(homepage, "Turn curiosity")
        self.assertContains(homepage, "Core Java Foundations")
        self.assertContains(self.client.get(reverse("academy:compiler")), "OneCompiler")
        page = self.client.get(reverse("academy:pathway"), {"goal":"data","hours":"10"})
        self.assertContains(page, "Data analyst pathway")
        self.assertContains(page, "SQL and Database Foundations")
        self.assertEqual(page.context["hours"],10)
        fallback = self.client.get(reverse("academy:pathway"), {"goal":"bad","hours":"-4"})
        self.assertEqual(fallback.context["goal"],"software")
        self.assertEqual(fallback.context["hours"],5)

    def test_seed_idempotently_and_grade(self):
        count = Lesson.objects.count()
        questions = QuizQuestion.objects.count()
        call_command("seed_academy", verbosity=0)
        self.assertEqual(Lesson.objects.count(),count)
        self.assertEqual(QuizQuestion.objects.count(),questions)
        user = get_user_model().objects.create_user(username="foundation-student",password="test-safe-password")
        self.client.force_login(user)
        c = Course.objects.get(slug="java-foundations")
        self.assertIsNone(_try_issue_course_certificate(user,c))
        for section in c.sections.all():
            for l in section.lessons.all():
                response = self.client.post(reverse("academy:lesson_detail",args=[c.slug,l.slug]),{"mark_complete":"1"})
                self.assertEqual(response.status_code,302)
            answer = {f"question_{q.pk}":q.correct_option for q in section.questions.all()}
            self.assertEqual(self.client.post(reverse("academy:section_quiz",args=[c.slug,section.pk]),answer).status_code,302)
        self.assertEqual(Certificate.objects.filter(student=user,course=c).count(),1)
        lesson = c.sections.first().lessons.first()
        self.assertContains(self.client.get(reverse("academy:lesson_detail",args=[c.slug,lesson.slug])), "compiler.js")
