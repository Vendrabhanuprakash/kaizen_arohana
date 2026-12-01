from django import forms
from .models import CapstoneSubmission


class CapstoneSubmissionForm(forms.ModelForm):
    class Meta:
        model = CapstoneSubmission
        fields = ("github_repo_url", "live_demo_url", "video_explanation_url", "project_summary")
        widgets = {
            "github_repo_url": forms.URLInput(attrs={
                "class": "form-control form-control-oasis",
                "placeholder": "https://github.com/your-username/your-project",
            }),
            "live_demo_url": forms.URLInput(attrs={
                "class": "form-control form-control-oasis",
                "placeholder": "https://your-project.onrender.com",
            }),
            "video_explanation_url": forms.URLInput(attrs={
                "class": "form-control form-control-oasis",
                "placeholder": "https://youtu.be/... or Google Drive share link",
            }),
            "project_summary": forms.Textarea(attrs={
                "class": "form-control form-control-oasis",
                "rows": 4,
                "placeholder": "Briefly describe the architecture, features built, and how you tested it.",
            }),
        }