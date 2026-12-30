from copy import deepcopy

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse


@override_settings(
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    },
)
class LoginOptionsTests(TestCase):
    def setUp(self):
        self.url = reverse("accounts:login")
        self.user = get_user_model().objects.create_user(
            username="review-student", email="review@example.test",
            password="LocalTestPassword123!",
        )

    def providers(self, google=False, github=False, facebook=False):
        providers = deepcopy(settings.SOCIALACCOUNT_PROVIDERS)
        for name, enabled in (
            ("google", google), ("github", github), ("facebook", facebook)
        ):
            providers[name]["APP"]["client_id"] = f"test-{name}" if enabled else ""
            providers[name]["APP"]["secret"] = "test-secret" if enabled else ""
        return providers

    def test_only_configured_providers_visible(self):
        with self.settings(SOCIALACCOUNT_PROVIDERS=self.providers(google=True)):
            page = self.client.get(self.url)
            self.assertContains(page, "Continue with Google")
            self.assertNotContains(page, "Continue with GitHub")
            self.assertNotContains(page, "Continue with Facebook")
            self.assertNotContains(page, "test-secret")

    def test_all_options_absent_when_unconfigured(self):
        with self.settings(SOCIALACCOUNT_PROVIDERS=self.providers()):
            page = self.client.get(self.url)
            self.assertContains(page, "Sign in to your account")
            self.assertNotContains(page, "Continue with Google")
            self.assertNotContains(page, "or use email and password")

    def test_valid_email_login_and_invalid_login(self):
        with self.settings(SOCIALACCOUNT_PROVIDERS=self.providers(google=True)):
            wrong = self.client.post(self.url, {"username": self.user.email, "password": "incorrect"})
            self.assertContains(wrong, 'role="alert"')
            self.assertContains(wrong, 'value="review@example.test"')
            self.assertNotContains(wrong, 'value="incorrect"')
            target = reverse("academy:course_list")
            valid = self.client.post(self.url, {"username": self.user.email, "password": "LocalTestPassword123!", "next": target})
            self.assertRedirects(valid, target, fetch_redirect_response=False)

    def test_username_login_rejects_external_redirect(self):
        with self.settings(SOCIALACCOUNT_PROVIDERS=self.providers()):
            page = self.client.post(self.url, {"username": self.user.username, "password": "LocalTestPassword123!", "next": "https://example.invalid/"})
            self.assertRedirects(page, reverse("academy:dashboard"), fetch_redirect_response=False)
