from django.db import migrations, models
import django.db.models.deletion
import django.core.validators

class Migration(migrations.Migration):
    dependencies = [("academy", "0002_alter_lesson_content_markdown")]
    operations = [
        migrations.AddField(model_name="course", name="is_test", field=models.BooleanField(default=False, help_text="Staff-only test course")),
        migrations.AddField(model_name="internshiptrack", name="is_test", field=models.BooleanField(default=False, help_text="Staff-only test internship")),
        migrations.AddField(model_name="internshiptrack", name="certificate_price_inr", field=models.PositiveIntegerField(default=0, help_text="Optional certificate price. Payment is not enabled by this field.")),
        migrations.AlterField(model_name="internshiptrack", name="duration_weeks", field=models.PositiveIntegerField(choices=[(1, "1 Week (Staff Test)"), (4, "4 Weeks (Legacy)"), (8, "8 Weeks (Core Full Stack)"), (12, "12 Weeks (Intermediate Full Stack)"), (14, "14 Weeks (Legacy)"), (16, "16 Weeks (Advanced Full Stack)")], default=8)),
        migrations.CreateModel(name="InternshipDay", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("day_number", models.PositiveSmallIntegerField()), ("title", models.CharField(max_length=200)), ("instructions", models.TextField()), ("is_submission", models.BooleanField(default=False)),
            ("milestone", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="days", to="academy.weeklymilestone")),
        ], options={"ordering": ["day_number"], "constraints": [models.UniqueConstraint(fields=("milestone", "day_number"), name="unique_internship_day"), models.CheckConstraint(condition=models.Q(day_number__gte=1, day_number__lte=7), name="internship_day_range")]}),
        migrations.CreateModel(name="InternshipDayProgress", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("completed_at", models.DateTimeField(auto_now_add=True)),
            ("day", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="academy.internshipday")),
            ("enrollment", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="day_progress", to="academy.internshipenrollment")),
        ], options={"constraints": [models.UniqueConstraint(fields=("enrollment", "day"), name="unique_internship_day_progress")]}),
        migrations.CreateModel(name="WeeklySubmission", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("github_repo_url", models.URLField(validators=[django.core.validators.RegexValidator(message="Enter a valid GitHub repository URL (e.g., https://github.com/username/project-repo).", regex=r"^https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/?$")])),
            ("work_summary", models.TextField(max_length=2000)), ("status", models.CharField(choices=[("SUBMITTED", "Submitted for review"), ("APPROVED", "Approved"), ("CHANGES_REQUESTED", "Changes requested")], default="SUBMITTED", max_length=20)), ("reviewer_notes", models.TextField(blank=True)), ("submitted_at", models.DateTimeField(auto_now=True)),
            ("enrollment", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="weekly_submissions", to="academy.internshipenrollment")), ("milestone", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="academy.weeklymilestone")),
        ], options={"constraints": [models.UniqueConstraint(fields=("enrollment", "milestone"), name="unique_weekly_submission")]}),
    ]
