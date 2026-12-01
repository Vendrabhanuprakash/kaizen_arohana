from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from .forms import StudentProfileForm, StudentRegistrationForm
from .models import StudentProfile


def register_view(request):
    if request.user.is_authenticated:
        return redirect("academy:dashboard")

    if request.method == "POST":
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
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

            login(request, user)
            messages.success(request, f"Welcome to Kaizen Arohana, {profile.full_name}!")
            return redirect("academy:dashboard")
    else:
        form = StudentRegistrationForm()

    return render(request, "accounts/register.html", {"form": form})


@login_required
def profile_edit_view(request):
    profile, _ = StudentProfile.objects.get_or_create(
        user=request.user,
        defaults={"full_name": request.user.get_full_name() or request.user.username},
    )
    if request.method == "POST":
        form = StudentProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Academic profile saved. You can now enroll in any internship track.")
            return redirect("academy:dashboard")
    else:
        form = StudentProfileForm(instance=profile)

    return render(request, "accounts/profile_edit.html", {"form": form, "profile": profile})