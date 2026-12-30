from copy import deepcopy

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse
from accounts.models import StudentProfile


@override_settings(
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    },
)
class RegistrationTests(TestCase):
    def setUp(self):
        self.url = reverse("accounts:register")
        self.data = {
            "username": "newstudent", "email": "student@example.test",
            "full_name": "Test Student", "college_name": "Test Engineering College",
            "roll_number": "TEST123", "branch": "CSE", "year_of_study": "2",
            "password1": "Local-Test-Pass-193!", "password2": "Local-Test-Pass-193!",
        }

    def test_form_contains_steps_and_required_fields(self):
        providers = deepcopy(settings.SOCIALACCOUNT_PROVIDERS)
        providers["google"]["APP"].update(client_id="test-google", secret="test-secret")
        with self.settings(SOCIALACCOUNT_PROVIDERS=providers):
            response = self.client.get(self.url, {"next": reverse("academy:course_list")})
        self.assertContains(response, "Continue with Google")
        self.assertContains(response, 'id="register-account"')
        self.assertContains(response, 'id="register-academic"')
        self.assertContains(response, 'name="roll_number"')
        self.assertContains(response, 'name="password2"')

    def test_registers_profile_and_signs_in_with_safe_next(self):
        target = reverse("academy:course_list")
        response = self.client.post(self.url, {**self.data, "next": target})
        self.assertRedirects(response, target, fetch_redirect_response=False)
        user = get_user_model().objects.get(username="newstudent")
        self.assertTrue(user.check_password(self.data["password1"]))
        self.assertEqual(self.client.session["_auth_user_id"], str(user.pk))
        self.assertEqual(user.profile.roll_number, "TEST123")
        self.assertTrue(user.profile.is_internship_ready())

    def test_duplicate_email_and_username_rejected(self):
        get_user_model().objects.create_user(username="NewStudent", email="STUDENT@example.test")
        response = self.client.post(self.url, self.data)
        self.assertContains(response, "An account already uses this email")
        self.assertContains(response, "This username is already taken")
        self.assertEqual(get_user_model().objects.count(), 1)

    def test_required_academic_fields_and_mismatch_rejected(self):
        response = self.client.post(self.url, {**self.data, "college_name": "", "password2": "different"})
        self.assertEqual(response.status_code, 200)
        self.assertIn("college_name", response.context["form"].errors)
        self.assertIn("password2", response.context["form"].errors)
        self.assertEqual(StudentProfile.objects.count(), 0)

    def test_external_next_is_ignored(self):
        response = self.client.post(self.url, {**self.data, "next": "https://example.invalid/"})
        self.assertRedirects(response, reverse("academy:dashboard"), fetch_redirect_response=False)
