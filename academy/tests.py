from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from .models import Course, InternshipTrack, InternshipDay, InternshipDayProgress, InternshipEnrollment, WeeklySubmission
from .views import internship_completion
from accounts.models import StudentProfile

@override_settings(SECURE_SSL_REDIRECT=False, ALLOWED_HOSTS=["testserver"], STORAGES={"default":{"BACKEND":"django.core.files.storage.FileSystemStorage"},"staticfiles":{"BACKEND":"django.contrib.staticfiles.storage.StaticFilesStorage"}})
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

from unittest.mock import patch
import hashlib
import hmac
import json
from .models import Certificate, CertificatePayment, RedeemCode

@override_settings(SECURE_SSL_REDIRECT=False, ALLOWED_HOSTS=["testserver"], STORAGES={"default":{"BACKEND":"django.core.files.storage.FileSystemStorage"},"staticfiles":{"BACKEND":"django.contrib.staticfiles.storage.StaticFilesStorage"}},
    RAZORPAY_KEY_ID="rzp_test_demo", RAZORPAY_KEY_SECRET="unit-test-secret",
    RAZORPAY_WEBHOOK_SECRET="unit-test-webhook", KAIZEN_PAID_CERTIFICATES=False)
class CertificateCheckoutTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_academy",verbosity=0)
        cls.staff=get_user_model().objects.create_user(username="staff-pay",is_staff=True,password="test")
        cls.other=get_user_model().objects.create_user(username="other",password="test")
        cls.cert=Certificate.objects.create(student=cls.staff,course=Course.objects.get(slug="test-course"),cert_type="COURSE",price_inr=50)
        cls.free=Certificate.objects.create(student=cls.other,course=Course.objects.get(slug="complete-python-programming-course"),cert_type="COURSE")
    def setUp(self):
        self.client.force_login(self.staff)
        self.checkout=reverse("academy:certificate_checkout",args=[self.cert.certificate_id])
        self.cert_url=reverse("academy:certificate_detail",args=[self.cert.certificate_id])
        self.confirm=reverse("academy:certificate_payment_confirm",args=[self.cert.certificate_id])
    def test_coupon_100_percent_and_ownership(self):
        self.assertRedirects(self.client.get(self.cert_url),self.checkout)
        self.assertContains(self.client.post(self.checkout,{"action":"preview","code":"TEST100"}),"₹0.00")
        self.assertEqual(self.client.post(self.checkout,{"action":"create","code":"TEST100"}).status_code,302)
        self.assertEqual(CertificatePayment.objects.get(certificate=self.cert).status,"REDEEMED")
        self.assertContains(self.client.get(self.cert_url),"TEST ONLY")
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(self.cert_url).status_code,404)
        self.assertEqual(self.client.get(reverse("academy:certificate_detail",args=[self.free.certificate_id])).status_code,200)
    @patch("academy.payments.api_request")
    def test_server_price_and_signature(self,api):
        api.return_value={"id":"order_test","amount":2500,"currency":"INR"}
        response=self.client.post(self.checkout,{"action":"create","code":"TEST50","amount":"1"})
        self.assertEqual(response.status_code,302)
        payment=CertificatePayment.objects.get(certificate=self.cert)
        self.assertEqual(payment.amount_paise,2500)
        self.assertEqual(payment.status,"PENDING")
        self.assertContains(self.client.get(self.checkout),"Pay ₹25.00")
        self.assertEqual(self.client.post(self.confirm,{"razorpay_order_id":"order_test","razorpay_payment_id":"pay_test","razorpay_signature":"wrong"}).status_code,400)
        valid=hmac.new(b"unit-test-secret",b"order_test|pay_test",hashlib.sha256).hexdigest()
        api.return_value={"id":"pay_test","order_id":"order_test","amount":2500,"currency":"INR","status":"captured","amount_refunded":0}
        self.assertEqual(self.client.post(self.confirm,{"razorpay_order_id":"order_test","razorpay_payment_id":"pay_test","razorpay_signature":valid}).status_code,200)
        payment.refresh_from_db()
        self.assertEqual(payment.status,"PAID")
        webhook=reverse("academy:razorpay_webhook")
        payload=json.dumps({"event":"payment.captured","payload":{"payment":{"entity":api.return_value}}})
        sig=hmac.new(b"unit-test-webhook",payload.encode(),hashlib.sha256).hexdigest()
        self.assertEqual(self.client.post(webhook,payload,content_type="application/json",HTTP_X_RAZORPAY_SIGNATURE=sig).status_code,200)
        self.assertEqual(CertificatePayment.objects.count(),1)
        self.assertEqual(self.client.post(webhook,payload,content_type="application/json",HTTP_X_RAZORPAY_SIGNATURE="bad").status_code,400)
    def test_invalid_or_expired_code(self):
        r=self.client.post(self.checkout,{"action":"create","code":"BOGUS"})
        self.assertContains(r,"invalid or expired")
        self.assertFalse(CertificatePayment.objects.filter(certificate=self.cert).exists())
