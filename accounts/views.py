from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from .forms import StudentProfileForm, StudentRegistrationForm
from .models import StudentProfile


def _safe_next(request):
    destination = request.POST.get("next") or request.GET.get("next") or ""
    if destination.startswith("/") and not destination.startswith("//") and url_has_allowed_host_and_scheme(destination, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        return destination
    return ""


def register_view(request):
    next_url = _safe_next(request)
    if request.user.is_authenticated:
        return redirect(next_url or "academy:dashboard")

    if request.method == "POST":
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                user = form.save(commit=False)
                user.email = form.cleaned_data["email"]
                user.save()

                profile, _ = StudentProfile.objects.get_or_create(user=user)
                profile.full_name = form.cleaned_data["full_name"]
                profile.college_name = form.cleaned_data["college_name"]
                profile.roll_number = form.cleaned_data["roll_number"]
                profile.branch = form.cleaned_data["branch"]
                profile.year_of_study = form.cleaned_data["year_of_study"]
                profile.save()

            login(request, user, backend="django.contrib.auth.backends.ModelBackend")
            messages.success(request, f"Welcome to Kaizen Arohana, {profile.full_name}!")
            return redirect(next_url or "academy:dashboard")
    else:
        form = StudentRegistrationForm()

    return render(request, "accounts/register.html", {"form": form, "next": next_url})


@login_required
def profile_edit_view(request):
    next_url = _safe_next(request)
    profile, _ = StudentProfile.objects.get_or_create(
        user=request.user,
        defaults={"full_name": request.user.get_full_name() or request.user.username},
    )
    if request.method == "POST":
        form = StudentProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Academic profile saved. You can now enroll in any internship track.")
            return redirect(next_url or "academy:dashboard")
    else:
        form = StudentProfileForm(instance=profile)

    return render(request, "accounts/profile_edit.html", {"form": form, "profile": profile, "next": next_url})