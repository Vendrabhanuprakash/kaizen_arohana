from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from .models import Course, InternshipTrack, InternshipDay, InternshipDayProgress, InternshipEnrollment, WeeklySubmission
from .views import internship_completion
from accounts.models import StudentProfile

@override_settings(SECURE_SSL_REDIRECT=False, ALLOWED_HOSTS=["testserver"])
class LMSUpgradeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.legacy = Course.objects.create(slug="legacy-example", title="Legacy", domain="Other", short_description="Old", is_published=True)
        call_command("seed_academy", verbosity=0)
        User = get_user_model()
        cls.student = User.objects.create_user(username="student", password="testpass")
        cls.staff = User.objects.create_user(username="staff", password="testpass", is_staff=True)
        for user in [cls.student, cls.staff]:
            profile, _ = StudentProfile.objects.get_or_create(user=user, defaults={"full_name":user.username})
            profile.full_name, profile.college_name, profile.roll_number, profile.branch = user.username, "Test College", user.username, "CSE"
            profile.save()

    def test_catalog_and_idempotent_seed(self):
        self.assertFalse(Course.objects.get(pk=self.legacy.pk).is_published)
        self.assertEqual(list(Course.objects.filter(is_published=True, is_test=False).values_list("title",flat=True)),["Python Course"])
        for weeks, price in [(8,50),(12,100),(16,150)]:
            track = InternshipTrack.objects.get(slug=f"python-full-stack-{weeks}w")
            self.assertEqual(track.certificate_price_inr,price)
            self.assertEqual(InternshipDay.objects.filter(milestone__track=track).count(),weeks*7)
        call_command("seed_academy",verbosity=0)
        self.assertEqual(InternshipDay.objects.count(),255)
        self.client.force_login(self.student)
        response=self.client.get(reverse("academy:internship_list"))
        self.assertContains(response,"Python Full Stack")
        self.assertNotContains(response,"Test Internship")
        self.assertNotContains(self.client.get(reverse("academy:course_list")),"Test Course")
        self.assertEqual(self.client.get(reverse("academy:course_detail",args=["test-course"])).status_code,404)

    def test_staff_test_internship_workflow(self):
        self.client.force_login(self.staff)
        track=InternshipTrack.objects.get(slug="test-internship-1w")
        enroll=reverse("academy:internship_enroll",args=[track.slug])
        self.assertEqual(self.client.post(enroll).status_code,302)
        enrollment=InternshipEnrollment.objects.get(track=track,student=self.staff)
        url=reverse("academy:internship_workspace",args=[track.slug])
        week=track.milestones.get()
        first,second,submit=week.days.all()
        self.assertContains(self.client.get(url),"Weekly project roadmap")
        self.client.post(url,{"action":"complete_day","day":second.pk})
        self.assertEqual(InternshipDayProgress.objects.count(),0)
        self.client.post(url,{"action":"complete_day","day":first.pk})
        self.client.post(url,{"action":"complete_day","day":second.pk})
        self.assertEqual(InternshipDayProgress.objects.count(),2)
        self.assertFalse(internship_completion(enrollment))
        self.client.post(url,{"action":"submit_week","day":submit.pk,"github_repo_url":"https://github.com/test/demo","work_summary":"Test weekly work"})
        item=WeeklySubmission.objects.get(enrollment=enrollment)
        self.assertEqual(item.status,"SUBMITTED")
        item.status="APPROVED"; item.save()
        self.assertTrue(internship_completion(enrollment))
        response=self.client.get(url)
        self.assertContains(response,"3/3 tasks")
        self.assertContains(response,"Submit final capstone")
        self.client.force_login(self.student)
        self.assertEqual(self.client.get(url).status_code,404)

    def test_student_cannot_skip_and_runner_disabled(self):
        self.client.force_login(self.student)
        track=InternshipTrack.objects.get(slug="python-full-stack-8w")
        self.client.post(reverse("academy:internship_enroll",args=[track.slug]))
        url=reverse("academy:internship_workspace",args=[track.slug])
        self.client.post(url,{"action":"capstone","github_repo_url":"https://github.com/test/demo","live_demo_url":"https://example.com","video_explanation_url":"https://example.com","project_summary":"Should not submit"})
        self.assertEqual(InternshipEnrollment.objects.get(student=self.student,track=track).status,"ACTIVE")
        self.assertEqual(self.client.post(reverse("academy:run_code"),data='{"code":"print(1)"}',content_type="application/json").status_code,503)
