from django import forms
from .models import CapstoneSubmission, MentorQuestion, WeeklySubmission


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

class WeeklySubmissionForm(forms.ModelForm):
    class Meta:
        model = WeeklySubmission
        fields = ("github_repo_url", "work_summary")
        widgets = {
            "github_repo_url": forms.URLInput(attrs={"class": "form-control", "placeholder": "https://github.com/username/project"}),
            "work_summary": forms.Textarea(attrs={"class": "form-control", "rows": 4, "placeholder": "Describe this week's changes, files and tests."}),
        }


class MentorQuestionForm(forms.ModelForm):
    class Meta:
        model = MentorQuestion
        fields = ("question",)
        widgets = {
            "question": forms.Textarea(attrs={
                "class": "form-control form-control-oasis",
                "rows": 3,
                "placeholder": "Explain what you tried, the exact error, and where you are stuck.",
            }),
        }
