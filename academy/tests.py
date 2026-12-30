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
        self.assertEqual(set(Course.objects.filter(is_published=True, is_test=False).values_list("title",flat=True)),{"Python Course", "Core Java Foundations", "Web Development Foundations", "SQL and Database Foundations", "Data Analysis Foundations"})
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
        InternshipEnrollment.objects.create(student=self.student,track=track)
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


@override_settings(SECURE_SSL_REDIRECT=False, ALLOWED_HOSTS=["testserver"], STORAGES={"default":{"BACKEND":"django.core.files.storage.FileSystemStorage"},"staticfiles":{"BACKEND":"django.contrib.staticfiles.storage.StaticFilesStorage"}})
class InternshipLoginRedirectTests(TestCase):
    def test_login_returns_to_duration_selection_and_application(self):
        call_command("seed_academy", verbosity=0)
        user = get_user_model().objects.create_user(username="duration-student", password="testpass")
        profile, _ = StudentProfile.objects.get_or_create(user=user, defaults={"full_name":"Test Student"})
        profile.full_name, profile.college_name, profile.roll_number, profile.branch = "Test Student", "Test College", "T1", "CSE"
        profile.save()
        next_url=reverse("academy:internship_apply", args=["python-full-stack"])
        login_url=reverse("accounts:login")
        response=self.client.post(login_url,{"username":"duration-student","password":"testpass","next":next_url})
        self.assertRedirects(response,next_url)
        catalog=self.client.get(next_url)
        public_catalog=self.client.get(reverse("academy:internship_list"))
        self.assertContains(public_catalog,"Apply for Python Full Stack",count=1)
        self.assertNotContains(public_catalog,"Apply for 8 Weeks")
        for weeks in [8,12,16]:
            self.assertContains(catalog, f"Apply for {weeks} Weeks")
        track=InternshipTrack.objects.get(slug="python-full-stack-12w")
        self.assertRedirects(self.client.post(reverse("academy:internship_enroll",args=[track.slug])),reverse("academy:internship_checkout",args=[track.slug]))
        self.assertEqual(InternshipEnrollment.objects.filter(student=user,track=track).count(),0)
        # Never allow a client-supplied external redirect.
        self.client.logout()
        response=self.client.post(login_url,{"username":"duration-student","password":"testpass","next":"https://example.com/"})
        self.assertRedirects(response,reverse("academy:dashboard"))

@override_settings(SECURE_SSL_REDIRECT=False, ALLOWED_HOSTS=["testserver"])
class CredentialPDFTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_academy", verbosity=0)
        cls.user = get_user_model().objects.create_user(username="pdf-student",password="testpass")
        cls.other = get_user_model().objects.create_user(username="pdf-other",password="testpass")
        profile, _ = StudentProfile.objects.get_or_create(user=cls.user, defaults={"full_name":"Example Student"})
        profile.full_name, profile.college_name, profile.roll_number, profile.branch = "Example Student", "Example College", "T123", "Computer Science"
        profile.save()
        cls.track = InternshipTrack.objects.get(slug="python-full-stack-8w")
        cls.enrollment = InternshipEnrollment.objects.create(student=cls.user,track=cls.track)
        cls.cert=Certificate.objects.create(student=cls.user, course=Course.objects.get(slug="complete-python-programming-course"),cert_type="COURSE")
    def test_preview_and_download_identical_and_private(self):
        self.client.force_login(self.user)
        for url in [reverse("academy:certificate_document", args=[self.cert.certificate_id]),reverse("academy:offer_document", args=[self.track.slug])]:
            preview=self.client.get(url)
            a=b"".join(preview.streaming_content)
            download=self.client.get(url+"?download=1")
            b=b"".join(download.streaming_content)
            self.assertEqual(preview.status_code,200)
            self.assertTrue(a.startswith(b"%PDF"))
            self.assertEqual(a,b)
            self.assertIn("inline",preview["Content-Disposition"])
            self.assertIn("attachment",download["Content-Disposition"])
            self.assertEqual(preview["X-Frame-Options"],"SAMEORIGIN")
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(reverse("academy:certificate_document", args=[self.cert.certificate_id])).status_code,404)
        self.assertEqual(self.client.get(reverse("academy:offer_document", args=[self.track.slug])).status_code,404)
    def test_direct_pdf_cannot_bypass_checkout(self):
        self.client.force_login(self.user)
        self.cert.price_inr=50
        self.cert.save()
        response=self.client.get(reverse("academy:certificate_document",args=[self.cert.certificate_id]))
        self.assertEqual(response.status_code,302)
        self.assertEqual(response.url,reverse("academy:certificate_checkout",args=[self.cert.certificate_id]))

from .models import InternshipPayment

@override_settings(SECURE_SSL_REDIRECT=False, ALLOWED_HOSTS=["testserver"],
    RAZORPAY_KEY_ID="rzp_live_unit_test", RAZORPAY_KEY_SECRET="admission-unit-test",
    RAZORPAY_WEBHOOK_SECRET="admission-webhook-test", KAIZEN_PAID_INTERNSHIPS=True)
class InternshipAdmissionCheckoutTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_academy", verbosity=0)
        cls.student=get_user_model().objects.create_user(username="new-student",password="test")
        cls.other=get_user_model().objects.create_user(username="second-student",password="test")
        for user in [cls.student,cls.other]:
            profile, _=StudentProfile.objects.get_or_create(user=user,defaults={"full_name":user.username})
            profile.college_name, profile.roll_number, profile.branch="Sample College",user.username,"CSE"
            profile.save()
        cls.track=InternshipTrack.objects.get(slug="python-full-stack-16w")
        cls.staff=get_user_model().objects.create_user(username="staff-test-admission",password="test",is_staff=True)
        profile,_=StudentProfile.objects.get_or_create(user=cls.staff,defaults={"full_name":"Staff Test"})
        profile.college_name,profile.roll_number,profile.branch="Sample College","TEST","CSE"
        profile.save()
        cls.coupon=RedeemCode.objects.create(code="SAVE20",discount_type="PERCENT",discount_value=20,test_only=False,usage_limit=1)
        cls.fixed=RedeemCode.objects.create(code="SAVE50",discount_type="FIXED",discount_value=50,test_only=False)
    def setUp(self):
        self.client.force_login(self.student)
        self.checkout=reverse("academy:internship_checkout",args=[self.track.slug])
        self.workspace=reverse("academy:internship_workspace",args=[self.track.slug])
        self.confirm=reverse("academy:internship_payment_confirm",args=[self.track.slug])

    def test_apply_requires_checkout_for_each_duration(self):
        for weeks, price in [(8,50),(12,100),(16,150)]:
            track=InternshipTrack.objects.get(slug=f"python-full-stack-{weeks}w")
            checkout=reverse("academy:internship_checkout",args=[track.slug])
            self.assertRedirects(self.client.post(reverse("academy:internship_enroll",args=[track.slug])),checkout)
            self.assertContains(self.client.get(checkout),f"₹{price}.00")
            self.assertEqual(self.client.get(reverse("academy:internship_workspace",args=[track.slug])).status_code,404)
            self.assertEqual(self.client.get(reverse("academy:offer_document",args=[track.slug])).status_code,404)
        self.assertEqual(InternshipEnrollment.objects.filter(student=self.student).count(),0)

    def test_profile_returns_to_selected_checkout(self):
        profile=self.student.profile
        profile.roll_number=""
        profile.save()
        response=self.client.get(self.checkout)
        profile_url=reverse("accounts:profile")+"?next="+self.checkout
        self.assertRedirects(response,profile_url)
        response=self.client.post(reverse("accounts:profile"), {"username":self.student.username,"email":"new-student@example.test","full_name":"Example Student","college_name":"Test College","roll_number":"123","branch":"CSE","year_of_study":"3","github_username":"","next":self.checkout})
        self.assertRedirects(response,self.checkout)

    def test_codes_and_payment_disabled(self):
        self.assertContains(self.client.post(self.checkout,{"action":"preview","code":"SAVE20"}),"₹120.00")
        self.assertContains(self.client.post(self.checkout,{"action":"preview","code":"SAVE50"}),"₹100.00")
        self.assertContains(self.client.post(self.checkout,{"action":"preview","code":"NOPE"}),"Invalid or expired")
        self.assertContains(self.client.post(self.checkout,{"action":"preview","code":"TEST100"}),"Invalid or expired")
        with self.settings(KAIZEN_PAID_INTERNSHIPS=False):
            self.assertContains(self.client.post(self.checkout,{"action":"create","code":"SAVE20"}),"not available yet")
        self.assertFalse(InternshipPayment.objects.exists())
        self.assertFalse(InternshipEnrollment.objects.filter(student=self.student).exists())

    @patch("academy.internship_payments.api_request")
    def test_verified_capture_unlocks_exact_track_and_includes_certificate(self, api):
        api.return_value={"id":"order_admission","amount":12000,"currency":"INR"}
        self.assertEqual(self.client.post(self.checkout,{"action":"create","code":"SAVE20","amount":"1"}).status_code,302)
        payment=InternshipPayment.objects.get(student=self.student,track=self.track)
        self.assertEqual(payment.amount_paise,12000)
        self.assertEqual(payment.status,"PENDING")
        self.assertFalse(InternshipEnrollment.objects.filter(student=self.student).exists())
        self.assertContains(self.client.get(self.checkout),"Pay ₹120.00")
        params={"razorpay_order_id":"order_admission","razorpay_payment_id":"pay_admission","razorpay_signature":"wrong"}
        self.assertEqual(self.client.post(self.confirm,params).status_code,400)
        params["razorpay_signature"]=hmac.new(b"admission-unit-test",b"order_admission|pay_admission",hashlib.sha256).hexdigest()
        api.return_value={"id":"pay_admission","order_id":"order_admission","amount":12000,"currency":"INR","status":"authorized"}
        self.assertEqual(self.client.post(self.confirm,params).status_code,409)
        self.assertFalse(InternshipEnrollment.objects.filter(student=self.student).exists())
        api.return_value={"id":"pay_admission","order_id":"order_admission","amount":12000,"currency":"INR","status":"captured","amount_refunded":0}
        self.assertEqual(self.client.post(self.confirm,params).json()["redirect"],self.workspace)
        self.assertEqual(self.client.post(self.confirm,params).status_code,200)
        payment.refresh_from_db()
        self.assertEqual(payment.status,"PAID")
        self.assertEqual(payment.enrollment.certificate_price_inr,0)
        self.assertEqual(payment.enrollment.track,self.track)
        self.assertEqual(InternshipEnrollment.objects.filter(student=self.student).count(),1)
        self.assertRedirects(self.client.get(self.checkout),self.workspace)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(self.workspace).status_code,404)
        self.assertContains(self.client.post(self.checkout,{"action":"preview","code":"SAVE20"}),"usage limit")

    @patch("academy.internship_payments.api_request")
    def test_webhook_recovery_and_duplicate(self,api):
        api.return_value={"id":"order_webhook","amount":15000,"currency":"INR"}
        self.client.post(self.checkout,{"action":"create"})
        payload=json.dumps({"event":"payment.captured","payload":{"payment":{"entity":{"id":"pay_webhook","order_id":"order_webhook","amount":15000,"currency":"INR","status":"captured"}}}}).encode()
        signature=hmac.new(b"admission-webhook-test",payload,hashlib.sha256).hexdigest()
        for _ in range(2):
            self.assertEqual(self.client.post(reverse("academy:razorpay_webhook"),payload,content_type="application/json",HTTP_X_RAZORPAY_SIGNATURE=signature).status_code,200)
        self.assertEqual(InternshipEnrollment.objects.filter(student=self.student,track=self.track).count(),1)
        self.assertEqual(InternshipPayment.objects.get(student=self.student).status,"PAID")

    def test_admin_full_discount_without_gateway(self):
        admin = get_user_model().objects.create_superuser(username="coupon-admin",email="coupon@example.test",password="local-test")
        self.client.force_login(admin)
        response=self.client.post(reverse("admin:academy_redeemcode_add"), {"code":"ONEFREE","discount_type":"PERCENT","discount_value":"100","active":"on","usage_limit":"1","_save":"Save"})
        self.assertEqual(response.status_code,302)
        self.assertTrue(RedeemCode.objects.filter(code="ONEFREE",test_only=False).exists())
        self.client.force_login(self.student)
        with self.settings(KAIZEN_PAID_INTERNSHIPS=False):
            self.assertContains(self.client.post(self.checkout,{"action":"preview","code":"ONEFREE"}),"₹0.00")
            self.assertRedirects(self.client.post(self.checkout,{"action":"create","code":"ONEFREE"}),self.workspace)
        self.assertEqual(InternshipPayment.objects.get(student=self.student).status,"REDEEMED")
        self.assertEqual(InternshipEnrollment.objects.get(student=self.student).certificate_price_inr,0)
        self.client.force_login(self.other)
        self.assertContains(self.client.post(self.checkout,{"action":"preview","code":"ONEFREE"}),"usage limit")

    def test_staff_full_redeem_and_existing_students(self):
        self.client.force_login(self.staff)
        track=InternshipTrack.objects.get(slug="test-internship-1w")
        checkout=reverse("academy:internship_checkout",args=[track.slug])
        self.assertRedirects(self.client.post(checkout,{"action":"create","code":"TEST100"}),reverse("academy:internship_workspace",args=[track.slug]))
        self.assertEqual(InternshipPayment.objects.get(student=self.staff).status,"REDEEMED")
        self.assertEqual(InternshipEnrollment.objects.get(student=self.staff).certificate_price_inr,0)
        self.client.force_login(self.student)
        existing=InternshipEnrollment.objects.create(student=self.student,track=self.track)
        self.assertRedirects(self.client.get(self.checkout),self.workspace)
        self.assertFalse(InternshipPayment.objects.filter(student=self.student).exists())
        self.assertEqual(existing.certificate_price_inr,0)


    @patch("academy.internship_payments.api_request")
    def test_edit_code_after_order_created_and_preserve_late_capture(self, api):
        api.return_value = {"id": "order_original", "amount": 15000, "currency": "INR"}
        self.client.post(self.checkout, {"action": "create"})
        self.assertContains(self.client.get(self.checkout), 'id="redeem-code"')
        api.return_value = {"id": "order_original", "status": "created", "attempts": 0, "amount_paid": 0}
        self.assertRedirects(self.client.post(self.checkout, {"action": "change", "code": "SAVE20"}), self.checkout)
        previous = InternshipPayment.objects.get(order_id="order_original")
        self.assertEqual(previous.status, "SUPERSEDED")
        pending = InternshipPayment.objects.get(student=self.student, track=self.track, status="PENDING")
        self.assertEqual(pending.amount_paise, 12000)
        self.assertIsNone(pending.order_id)
        self.assertContains(self.client.get(self.checkout), "₹120.00")
        api.return_value = {"id": "order_discounted", "amount": 12000, "currency": "INR"}
        self.client.post(self.checkout, {"action": "create"})
        from .internship_payments import apply_capture
        pending.refresh_from_db()
        self.assertTrue(apply_capture(pending, {"id": "pay_discounted", "order_id": "order_discounted", "amount": 12000, "currency": "INR", "status": "captured"}))
        self.assertTrue(apply_capture(previous, {"id": "pay_late", "order_id": "order_original", "amount": 15000, "currency": "INR", "status": "captured"}))
        previous.refresh_from_db()
        self.assertEqual(previous.status, "DUPLICATE")
        self.assertEqual(previous.payment_id, "pay_late")
        self.assertEqual(InternshipEnrollment.objects.filter(student=self.student, track=self.track).count(), 1)

    @patch("academy.internship_payments.api_request")
    def test_attempted_order_cannot_be_replaced(self, api):
        api.return_value = {"id": "order_attempted", "amount": 15000, "currency": "INR"}
        self.client.post(self.checkout, {"action": "create"})
        self.assertContains(self.client.post(self.checkout, {"action": "change", "code": "INVALID"}), "Invalid or expired")
        api.return_value = {"id": "order_attempted", "status": "attempted", "attempts": 1, "amount_paid": 0}
        self.assertContains(self.client.post(self.checkout, {"action": "change", "code": "SAVE20"}), "previous order has a payment attempt")
        payment = InternshipPayment.objects.get(student=self.student, track=self.track)
        self.assertEqual(payment.status, "PENDING")
        self.assertEqual(payment.amount_paise, 15000)

    @patch("academy.internship_payments.api_request")
    def test_full_discount_can_replace_unused_order(self, api):
        RedeemCode.objects.create(code="FREEAFTER", discount_type="PERCENT", discount_value=100, test_only=False)
        api.return_value = {"id": "order_free_retry", "amount": 15000, "currency": "INR"}
        self.client.post(self.checkout, {"action": "create"})
        api.return_value = {"id": "order_free_retry", "status": "created", "attempts": 0, "amount_paid": 0}
        self.assertRedirects(self.client.post(self.checkout, {"action": "change", "code": "FREEAFTER"}), self.checkout)
        self.assertContains(self.client.get(self.checkout), "Redeem &amp; enroll")
        self.assertFalse(InternshipEnrollment.objects.filter(student=self.student, track=self.track).exists())
        self.assertRedirects(self.client.post(self.checkout, {"action": "create"}), self.workspace)
        self.assertEqual(InternshipPayment.objects.get(student=self.student, track=self.track, status="REDEEMED").amount_paise, 0)


@override_settings(
    SECURE_SSL_REDIRECT=False,
    ALLOWED_HOSTS=["testserver"],
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    },
)
class BeginnerInternshipSupportTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_academy", verbosity=0)
        User = get_user_model()
        cls.student = User.objects.create_user(username="beginner", password="testpass")
        profile = StudentProfile.objects.create(
            user=cls.student,
            full_name="Beginner Student",
            college_name="Test College",
            roll_number="B001",
            branch="CSE",
        )
        cls.track = InternshipTrack.objects.get(slug="python-full-stack-8w")
        cls.enrollment = InternshipEnrollment.objects.create(student=cls.student, track=cls.track)

    def setUp(self):
        self.client.force_login(self.student)
        self.workspace = reverse("academy:internship_workspace", args=[self.track.slug])

    def complete_orientation(self):
        response = self.client.post(self.workspace, {
            "action": "readiness",
            "r1": "a", "r2": "a", "r3": "a", "r4": "a", "r5": "a",
        })
        self.assertRedirects(response, self.workspace)
        response = self.client.post(self.workspace, {
            "action": "choose_project",
            "project_choice": "OPPORTUNITY",
        })
        self.assertRedirects(response, self.workspace)

    def test_readiness_project_choice_and_starter_download(self):
        self.complete_orientation()
        self.enrollment.refresh_from_db()
        self.assertEqual(self.enrollment.readiness_score, 5)
        self.assertEqual(self.enrollment.project_choice, "OPPORTUNITY")
        self.assertIsNotNone(self.enrollment.orientation_completed_at)
        response = self.client.get(
            reverse("academy:internship_starter_kit", args=[self.track.slug])
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/zip")
        self.assertIn("starter.zip", response["Content-Disposition"])

    def test_knowledge_and_ready_stage_gate_daily_completion(self):
        from .internship_beginner_support import knowledge_answers
        from .models import InternshipTaskStatus

        self.complete_orientation()
        day = InternshipDay.objects.filter(
            milestone__track=self.track, milestone__week_number=1, day_number=1
        ).get()
        day_url = f"{self.workspace}?day={day.id}"
        response = self.client.post(self.workspace, {
            "action": "complete_day", "day": day.id,
        })
        self.assertRedirects(response, day_url)
        self.assertFalse(
            InternshipDayProgress.objects.filter(enrollment=self.enrollment, day=day).exists()
        )

        payload = {"action": "knowledge_check", "day": day.id}
        payload.update(knowledge_answers("setup"))
        self.assertRedirects(self.client.post(self.workspace, payload), day_url)
        status = InternshipTaskStatus.objects.get(enrollment=self.enrollment, day=day)
        self.assertTrue(status.knowledge_checked)

        self.assertRedirects(self.client.post(self.workspace, {
            "action": "stage", "day": day.id, "stage": "READY",
        }), day_url)
        self.assertRedirects(self.client.post(self.workspace, {
            "action": "complete_day", "day": day.id,
        }), day_url)
        self.assertTrue(
            InternshipDayProgress.objects.filter(enrollment=self.enrollment, day=day).exists()
        )
