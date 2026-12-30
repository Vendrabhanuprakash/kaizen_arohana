from xml.etree.ElementTree import Element, SubElement, tostring
from django.conf import settings
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.utils.text import Truncator
from django.views.decorators.http import require_safe
from .context_processors import public_origin
from .models import Course, InternshipTrack
from .course_journey import PROJECTS
from .views import PUBLIC_PROGRAMS

def published_courses():
    return Course.objects.filter(is_published=True, is_test=False)

def active_options(program):
    return InternshipTrack.objects.filter(is_active=True, is_test=False, slug__in=PUBLIC_PROGRAMS.get(program, ())).order_by("duration_weeks")

@require_safe
def course_overview(request, course_slug):
    course = get_object_or_404(published_courses().prefetch_related("sections__lessons"), slug=course_slug)
    return render(request, "academy/program_overview.html", {
        "course": course, "project": PROJECTS.get(course.slug), "seo_title": f"{course.title} — Free Online Course | {settings.SITE_BRAND_NAME}",
        "seo_description": Truncator(course.short_description).chars(155), "seo_indexable": True,
    })

@require_safe
def internship_overview(request, program):
    options = list(active_options(program).prefetch_related("milestones"))
    if not options:
        raise Http404
    track = options[0]
    return render(request, "academy/program_overview.html", {
        "track": track, "tracks": options, "program_slug": program,
        "is_genai": program == "generative-ai",
        "seo_title": f"{track.title} Virtual Internship | {settings.SITE_BRAND_NAME}",
        "seo_description": Truncator(track.overview).chars(155), "seo_indexable": True,
    })

@require_safe
def robots(request):
    return HttpResponse(f"User-agent: *\nDisallow: /admin/\nSitemap: {public_origin()}/sitemap.xml\n", content_type="text/plain; charset=utf-8")

@require_safe
def sitemap(request):
    paths = [reverse("academy:" + name) for name in ("home", "course_list", "internship_list", "verify_certificate")]
    paths += [reverse("academy:course_overview", args=[slug]) for slug in published_courses().values_list("slug", flat=True)]
    active_slugs = set(InternshipTrack.objects.filter(is_active=True, is_test=False).values_list("slug", flat=True))
    paths += [reverse("academy:internship_overview", args=[program]) for program, slugs in PUBLIC_PROGRAMS.items() if active_slugs.intersection(slugs)]
    root = Element("urlset", {"xmlns": "http://www.sitemaps.org/schemas/sitemap/0.9"})
    for path in paths:
        SubElement(SubElement(root, "url"), "loc").text = public_origin() + path
    return HttpResponse(tostring(root, encoding="utf-8", xml_declaration=True), content_type="application/xml; charset=utf-8")
