from django.contrib.auth import get_user_model
from django.http import QueryDict
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .internship_journey import BANK, WEEKS, GENAI_WEEKS, activity_for, check_activity, daily_brief
from .internship_curriculum import TRACKS
from .genai_internship_curriculum import GENAI_TRACKS
from .models import InternshipTrack, InternshipEnrollment, WeeklyMilestone, InternshipDay, InternshipDayProgress, InternshipTaskStatus, WeeklySubmission


class InternshipActivityTests(SimpleTestCase):
    def test_every_day_has_unique_valid_activity(self):
        self.assertEqual(set(BANK), set(WEEKS) | set(GENAI_WEEKS))
        prompts = set()
        for key in BANK:
            for day in range(1, 7):
                activity = activity_for(key, day)
                self.assertNotIn(activity["prompt"], prompts)
                prompts.add(activity["prompt"])
                post = QueryDict(mutable=True)
                if activity["kind"] == "order":
                    post.setlist("order_answer", activity["answer"])
                else:
                    post["answer"] = activity["answer"]
                self.assertTrue(check_activity(activity, post))
                self.assertFalse(check_activity(activity, QueryDict("answer=invalid")))
                self.assertTrue(daily_brief(key, day)["assignment"])
        self.assertEqual(len(prompts), 192)
        for tracks in (TRACKS, GENAI_TRACKS):
            for duration, keys in tracks.items():
                self.assertEqual(len(keys), duration)
                self.assertTrue(all(key in BANK for key in keys))


@override_settings(SECURE_SSL_REDIRECT=False, ALLOWED_HOSTS=["testserver"],
                   STORAGES={"default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
                             "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"}})
class InternshipContinuityTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.student = get_user_model().objects.create_user(username="internjourney", password="test")
        cls.other = get_user_model().objects.create_user(username="internother", password="test")
        cls.track = InternshipTrack.objects.filter(slug="python-full-stack-8w").first()
        if not cls.track:
            cls.track = InternshipTrack.objects.create(slug="python-full-stack-8w", title="Python Full Stack", domain="Python", duration_weeks=8, overview="Project internship")
        cls.enrollment = InternshipEnrollment.objects.create(student=cls.student, track=cls.track, project_choice="OPPORTUNITY", readiness_completed_at=timezone.now())
        cls.week, _ = WeeklyMilestone.objects.get_or_create(track=cls.track, week_number=1, defaults={"title":"Foundation","objectives_markdown":"Python","deliverable_summary":"CLI project"})
        cls.first, _ = InternshipDay.objects.get_or_create(milestone=cls.week, day_number=1, defaults={"title":"Set up","instructions":"Set up Python"})
        cls.second, _ = InternshipDay.objects.get_or_create(milestone=cls.week, day_number=2, defaults={"title":"Model","instructions":"Model records"})

    def setUp(self):
        self.client.force_login(self.student)
        self.url = reverse("academy:internship_workspace", args=[self.track.slug])

    def test_feedback_completion_and_resume(self):
        key = TRACKS[8][0]
        first = activity_for(key, 1)
        response = self.client.get(self.url)
        self.assertContains(response, first["prompt"])
        self.assertNotContains(response, activity_for(key, 2)["prompt"])
        self.assertContains(response, "Today's mission")
        payload = {"action":"knowledge_check","day":self.first.pk,"answer":"invalid"}
        self.assertFalse(self.client.post(self.url, payload, HTTP_ACCEPT="application/json").json()["correct"])
        payload["answer"] = first["answer"]
        self.assertTrue(self.client.post(self.url, payload, HTTP_ACCEPT="application/json").json()["correct"])
        self.assertFalse(InternshipDayProgress.objects.filter(enrollment=self.enrollment).exists())
        self.assertTrue(InternshipTaskStatus.objects.get(enrollment=self.enrollment, day=self.first).knowledge_checked)
        self.assertRedirects(self.client.post(self.url, {"action":"complete_day","day":self.first.pk}),
                             f"{self.url}?day={self.second.pk}#lesson", fetch_redirect_response=False)
        self.assertEqual(self.client.get(self.url).context["selected_day"], self.second)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(self.url).status_code,404)

    def test_past_progress_not_lost(self):
        InternshipTaskStatus.objects.create(enrollment=self.enrollment, day=self.first, knowledge_checked=True)
        self.assertContains(self.client.get(self.url), "Passed")
        self.assertRedirects(self.client.post(self.url, {"action":"complete_day","day":self.first.pk}),
                             f"{self.url}?day={self.second.pk}#lesson", fetch_redirect_response=False)
