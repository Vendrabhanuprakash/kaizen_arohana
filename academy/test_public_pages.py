from xml.etree import ElementTree
from django.test import TestCase, override_settings
from django.urls import reverse
from .models import Course, CourseSection, InternshipTrack

@override_settings(STORAGES={"default": {"BACKEND": "django.core.files.storage.FileSystemStorage"}, "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"}})
class PublicPageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.course = Course.objects.create(title="Python Programming", slug="python-public",
                    domain="Programming", short_description="Learn Python with exercises.", is_published=True)
        CourseSection.objects.create(course=cls.course, title="Fundamentals")
        Course.objects.create(title="Internal test", slug="staff-only", domain="Testing",
                    short_description="Not publicly available", is_published=True, is_test=True)
        Course.objects.create(title="Draft", slug="draft", domain="Testing",
                    short_description="Unpublished", is_published=False)
        for weeks in (8, 12, 16):
            InternshipTrack.objects.create(title="Python Full Stack", slug=f"python-full-stack-{weeks}w",
                    domain="Development", duration_weeks=weeks, overview="Build a full stack application.",
                    enrollment_price_inr=50)

    def test_public_pages_and_sitemap(self):
        course_path = reverse("academy:course_overview", args=[self.course.slug])
        internship_path = reverse("academy:internship_overview", args=["python-full-stack"])
        for path in ("/", "/courses/", "/internships/", course_path, internship_path, "/verify/"):
            response = self.client.get(path)
            self.assertContains(response, 'content="index,follow,max-image-preview:large"')
            self.assertContains(response, 'rel="canonical"')
        self.assertContains(self.client.get(course_path), "Fundamentals")
        self.assertContains(self.client.get(internship_path), "16 weeks")
        sitemap = ElementTree.fromstring(self.client.get("/sitemap.xml").content)
        locations = [item.text for item in sitemap.iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
        self.assertTrue(any(url.endswith(course_path) for url in locations))
        self.assertTrue(any(url.endswith(internship_path) for url in locations))
        self.assertFalse(any("staff-only" in url or "draft" in url or "dashboard" in url for url in locations))
        self.assertContains(self.client.get("/robots.txt"), "/sitemap.xml")

    def test_private_and_unknown_content(self):
        for slug in ("draft", "staff-only"):
            self.assertEqual(self.client.get(reverse("academy:course_overview", args=[slug])).status_code, 404)
        self.assertEqual(self.client.get(reverse("academy:internship_overview", args=["not-a-program"])).status_code, 404)
        self.assertContains(self.client.get("/verify/?id=NOT-FOUND"), 'content="noindex,follow"')
        self.assertContains(self.client.get("/courses/?q=python"), 'content="noindex,follow"')
        self.assertEqual(self.client.get("/dashboard/").status_code, 302)
