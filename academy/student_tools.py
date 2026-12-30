"""Student self-service tools. No AI API or student data sent to a model."""
from django.shortcuts import render
from django.views.decorators.http import require_safe
from .models import Course

PATHS = {
    "software": ("Software developer", ("java-foundations", "complete-python-programming-course", "web-development-foundations", "sql-data-foundations"), "Build a campus event tracker with input validation, filters and tests."),
    "web": ("Web developer", ("web-development-foundations", "complete-python-programming-course", "sql-data-foundations"), "Build a responsive student opportunity board with search and accessible forms."),
    "data": ("Data analyst", ("sql-data-foundations", "complete-python-programming-course", "data-analysis-foundations"), "Analyze a fictional campus survey and explain three findings with evidence."),
    "ai": ("AI developer", ("complete-python-programming-course", "data-analysis-foundations", "sql-data-foundations"), "Build a simple baseline classifier using non-sensitive data, then evaluate its errors."),
}

@require_safe
def pathway(request):
    goal = request.GET.get("goal", "software")
    if goal not in PATHS:
        goal = "software"
    hours = request.GET.get("hours", "5")
    hours = int(hours) if hours in {"3", "5", "10"} else 5
    name, slugs, project = PATHS[goal]
    courses = {c.slug: c for c in Course.objects.filter(slug__in=slugs, is_published=True, is_test=False)}
    plan = [courses[slug] for slug in slugs if slug in courses]
    total = sum(c.estimated_hours for c in plan)
    return render(request, "academy/pathway.html", {
        "goals": [(key, value[0]) for key, value in PATHS.items()],
        "goal": goal, "hours": hours, "name": name, "plan": plan,
        "project": project, "weeks": (total + hours - 1) // hours, "total": total,
    })

@require_safe
def compiler(request):
    return render(request, "academy/compiler.html")
