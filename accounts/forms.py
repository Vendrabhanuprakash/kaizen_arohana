from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import StudentProfile


class StudentRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    full_name = forms.CharField(
        max_length=150,
        help_text="Exact name to print on your Offer Letters & Certificates.",
    )
    college_name = forms.CharField(max_length=200, required=True)
    roll_number = forms.CharField(max_length=50, required=True)
    branch = forms.CharField(max_length=100, required=True)
    year_of_study = forms.ChoiceField(choices=[("", "Select your year")] + StudentProfile.YEAR_CHOICES)

    class Meta:
        model = User
        fields = ("username", "email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            css = "form-select form-select-oasis" if isinstance(field.widget, forms.Select) else "form-control form-control-oasis"
            field.widget.attrs.update({"class": css})
        placeholders = {
            "full_name": "Full name",
            "username": "Choose a username",
            "email": "you@example.com",
            "password1": "Create a password",
            "password2": "Confirm your password",
            "college_name": "College or university name",
            "roll_number": "Roll or hall ticket number",
            "branch": "e.g. CSE, AIML, ECE",
        }
        for name, placeholder in placeholders.items():
            self.fields[name].widget.attrs["placeholder"] = placeholder
        self.fields["full_name"].help_text = "Use the name you want printed on certificates."
        self.fields["username"].help_text = "Letters, numbers and @/./+/-/_ only."
        self.fields["password1"].help_text = "Use at least 8 characters and avoid common passwords or personal details."
        self.fields["password2"].help_text = ""
        self.fields["full_name"].widget.attrs["autocomplete"] = "name"
        self.fields["email"].widget.attrs["autocomplete"] = "email"

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("This username is already taken. Choose another one.")
        return username

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account already uses this email. Please sign in or reset your password.")
        return email

class StudentProfileForm(forms.ModelForm):
    username = forms.CharField(
        max_length=150,
        required=True,
        help_text="Used when signing in with username and password.",
    )
    email = forms.EmailField(
        required=True,
        help_text="Your primary email address.",
    )

    class Meta:
        model = StudentProfile
        fields = [
            "full_name",
            "college_name",
            "roll_number",
            "branch",
            "year_of_study",
            "github_username",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user_id:
            self.fields["username"].initial = self.instance.user.username
            self.fields["email"].initial = self.instance.user.email

        # Reorder so Account Credentials appear first
        ordered = ["username", "email"] + list(self.Meta.fields)
        self.order_fields(ordered)

        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control form-control-oasis")

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        qs = User.objects.filter(username__iexact=username)
        if self.instance and self.instance.user_id:
            qs = qs.exclude(pk=self.instance.user_id)
        if qs.exists():
            raise forms.ValidationError("This username is already taken. Choose another one.")
        return username

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        qs = User.objects.filter(email__iexact=email)
        if self.instance and self.instance.user_id:
            qs = qs.exclude(pk=self.instance.user_id)
        if qs.exists():
            raise forms.ValidationError("Another account is already registered with this email.")
        return email

    def save(self, commit=True):
        profile = super().save(commit=False)
        user = profile.user
        user.username = self.cleaned_data["username"]
        user.email = self.cleaned_data["email"]
        if commit:
            user.save(update_fields=["username", "email"])
            profile.save()
        return profile