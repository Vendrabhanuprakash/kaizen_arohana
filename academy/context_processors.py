import json
import os
from django.conf import settings
from django.templatetags.static import static

PUBLIC_PAGES = {
    "home": ("Online Courses & Virtual Internships", "Learn programming with free self-paced courses and guided virtual project internships. Build a portfolio, submit GitHub projects and earn verifiable credentials."),
    "course_list": ("Free Programming & Engineering Courses", "Explore free self-paced programming and engineering courses with practical lessons, code examples and assessments."),
    "internship_list": ("Virtual Project Internships for Engineering Students", "Explore guided Python full stack and generative AI virtual internships. Compare available durations, project requirements and one-time enrollment fees."),
    "verify_certificate": ("Verify a Certificate or Internship Offer Letter", "Verify an issued certificate or internship offer letter using its unique document ID."),
}

def public_origin():
    return (os.getenv("PUBLIC_SITE_URL") or os.getenv("RENDER_EXTERNAL_URL") or "https://kaizen-arohana.onrender.com").rstrip("/")

def site_branding(request):
    brand = settings.SITE_BRAND_NAME
    name = getattr(request.resolver_match, "url_name", "")
    title, description = PUBLIC_PAGES.get(name, ("Student Portal", "Access your courses, projects and student records."))
    indexable = name in PUBLIC_PAGES and not (name == "verify_certificate" and bool(request.GET)) and not (name == "course_list" and bool(request.GET)) and not getattr(request.user, "is_staff", False)
    origin = public_origin()
    data = {"@context": "https://schema.org", "@type": "WebSite", "name": brand, "url": origin + "/", "publisher": {"@type": "Organization", "name": brand, "url": origin + "/"}}
    return {
        "SITE_BRAND_NAME": brand,
        "seo_title": f"{title} | {brand}",
        "seo_description": description,
        "seo_indexable": indexable,
        "seo_canonical": origin + request.path,
        "seo_image": origin + static("images/kaizen-hero.webp"),
        "seo_json_ld": json.dumps(data).replace("<", "\\u003c"),
    }
