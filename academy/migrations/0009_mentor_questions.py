from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("academy", "0008_beginner_internship_support"),
    ]

    operations = [
        migrations.CreateModel(
            name="MentorQuestion",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("question", models.TextField(max_length=1500)),
                ("response", models.TextField(blank=True, max_length=3000)),
                ("status", models.CharField(choices=[("OPEN", "Awaiting mentor response"), ("ANSWERED", "Answered")], default="OPEN", max_length=10)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("answered_at", models.DateTimeField(blank=True, null=True)),
                ("day", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to="academy.internshipday")),
                ("enrollment", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="mentor_questions", to="academy.internshipenrollment")),
            ],
            options={"ordering": ["-created_at"]},
        ),
    ]
