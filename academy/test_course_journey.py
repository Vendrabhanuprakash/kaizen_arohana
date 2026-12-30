from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Course, CourseSection, Lesson, LessonPractice, LessonProgress, QuizQuestion, SectionQuizAttempt
from .course_journey import ACTIVITIES, PROJECTS, check_answer
from .course_sandbox import query_sample_database


@override_settings(SECURE_SSL_REDIRECT=False, ALLOWED_HOSTS=["testserver"],
                   STORAGES={"default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
                             "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"}})
class CourseJourneyTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.student = get_user_model().objects.create_user(username="journey", password="test")
        cls.other = get_user_model().objects.create_user(username="journey-other", password="test")
        cls.course = Course.objects.create(slug="complete-python-programming-course", title="Python Course",
                                           domain="Python", short_description="Learn Python", is_published=True)
        cls.sec = CourseSection.objects.create(course=cls.course, title="Start", order=1)
        cls.first = Lesson.objects.create(section=cls.sec, title="First program",
            slug="installing-running-python-and-print", order=1, content_markdown="Learn to print.")
        cls.second = Lesson.objects.create(section=cls.sec, title="Variables",
            slug="variables-data-types-and-references", order=2, content_markdown="Learn variables.")
        cls.quiz = QuizQuestion.objects.create(section=cls.sec, question_text="What's an int?",
            option_a="Number", option_b="String", option_c="None", option_d="List", correct_option="A")
        cls.next_sec = CourseSection.objects.create(course=cls.course, title="Next", order=2)
        cls.third = Lesson.objects.create(section=cls.next_sec, title="Menu",
            slug="while-loops-and-termination", order=1, content_markdown="Learn loops.")

    def setUp(self):
        self.client.force_login(self.student)
        self.course_url = reverse("academy:course_detail", args=[self.course.slug])
        self.lesson_url = reverse("academy:lesson_detail", args=[self.course.slug, self.first.slug])

    def test_curriculum_and_activity_coverage(self):
        self.assertEqual(len(ACTIVITIES), 47)
        self.assertEqual(len(PROJECTS), 5)
        for a in ACTIVITIES.values():
            self.assertTrue(check_answer(a, a["answer"]))
            self.assertFalse(check_answer(a, "impossible invalid response"))
            if a["kind"] == "order":
                self.assertEqual(sorted(a["answer"]), list(range(len(a["options"]))))
            elif a["kind"] == "choice":
                self.assertLess(a["answer"], len(a["options"]))

    def test_practice_feedback_is_saved_per_user_without_marking_lesson_complete(self):
        response = self.client.get(self.lesson_url)
        self.assertContains(response, "Campus Study Planner")
        self.assertContains(response, "Predict the output")
        self.assertContains(response, "Code workspace")
        wrong = self.client.post(self.lesson_url, {"check_practice": "1", "answer": "wrong"}, HTTP_ACCEPT="application/json")
        self.assertFalse(wrong.json()["correct"])
        self.assertNotIn("ready", wrong.json()["message"])
        right = self.client.post(self.lesson_url, {"check_practice": "1", "answer": "Campus Planner ready"}, HTTP_ACCEPT="application/json")
        self.assertTrue(right.json()["correct"])
        attempt = LessonPractice.objects.get(student=self.student, lesson=self.first)
        self.assertEqual(attempt.attempts, 2)
        self.assertTrue(attempt.passed)
        self.assertFalse(LessonProgress.objects.exists())
        self.client.post(self.lesson_url, {"check_practice": "1", "answer": "wrong"}, HTTP_ACCEPT="application/json")
        attempt.refresh_from_db()
        self.assertTrue(attempt.passed)
        self.client.force_login(self.other)
        self.assertFalse(self.client.get(self.lesson_url).context["practice_passed"])

    def test_resume_reaches_next_unfinished_lesson_or_quiz(self):
        self.assertRedirects(self.client.get(self.course_url), self.lesson_url, fetch_redirect_response=False)
        LessonProgress.objects.create(student=self.student, lesson=self.first)
        second_url = reverse("academy:lesson_detail", args=[self.course.slug, self.second.slug])
        self.assertRedirects(self.client.get(self.course_url), second_url, fetch_redirect_response=False)
        LessonProgress.objects.create(student=self.student, lesson=self.second)
        quiz_url = reverse("academy:section_quiz", args=[self.course.slug, self.sec.pk])
        self.assertRedirects(self.client.get(self.course_url), quiz_url, fetch_redirect_response=False)
        SectionQuizAttempt.objects.create(student=self.student, section=self.sec, score_percent=100, passed=True)
        self.assertRedirects(self.client.get(self.course_url), reverse("academy:lesson_detail", args=[self.course.slug, self.third.slug]), fetch_redirect_response=False)

    def test_order_activity_and_public_overview(self):
        url = reverse("academy:lesson_detail", args=[self.course.slug, self.third.slug])
        self.assertContains(self.client.get(url), "Arrange the workflow")
        response = self.client.post(url, {"check_practice":"1","order_answer":["1","3","0","2"]}, HTTP_ACCEPT="application/json")
        self.assertTrue(response.json()["correct"])
        public = self.client.get(reverse("academy:course_overview", args=[self.course.slug]))
        self.assertContains(public, "Build Campus Study Planner")
        self.assertContains(public, "First program")

    def test_sql_lab_is_isolated_and_read_only(self):
        self.assertIn("2 | 3", query_sample_database("SELECT course_id, COUNT(*) FROM enrollments GROUP BY course_id")["output"])
        for query in ["DROP TABLE courses", "UPDATE courses SET hours=0", "ATTACH DATABASE '/tmp/file' AS x",
                      "SELECT load_extension('something')", "SELECT * FROM courses; SELECT * FROM enrollments",
                      "WITH RECURSIVE x(n) AS (SELECT 1 UNION ALL SELECT n+1 FROM x) SELECT COUNT(*) FROM x"]:
            self.assertEqual(query_sample_database(query)["status"], "error")
        url = reverse("academy:run_code")
        self.assertContains(self.client.post(url, {"language": "sql", "code": "SELECT title FROM courses ORDER BY hours DESC"}, content_type="application/json"), "Python")
        self.client.logout()
        self.assertEqual(self.client.post(url, {"language": "sql", "code": "SELECT title FROM courses"}, content_type="application/json").status_code, 302)

    @patch("academy.views.sandbox_configured", return_value=False)
    def test_unconfigured_external_coding_is_truthful(self, configured):
        result = self.client.post(reverse("academy:run_code"), {"language":"java","code":"public class Main {}"}, content_type="application/json")
        self.assertEqual(result.status_code, 503)
        self.assertIn("external", result.json()["error"])

    @patch("academy.views.execute_external", return_value={"status":"ok","output":"hello","error":""})
    @patch("academy.views.sandbox_configured", return_value=True)
    def test_configured_external_coding_delegates(self, configured, execute):
        result = self.client.post(reverse("academy:run_code"), {"language":"python","code":"print('hello')","stdin":""}, content_type="application/json")
        self.assertEqual(result.json()["output"], "hello")
        execute.assert_called_once_with("python", "print('hello')", "")
