from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("academy", "0007_checkout_retry"),
    ]

    operations = [
        migrations.AddField(
            model_name="internshipenrollment",
            name="project_choice",
            field=models.CharField(
                blank=True,
                choices=[
                    ("OPPORTUNITY", "Opportunity Tracker"),
                    ("EXPENSE", "Expense Tracker"),
                    ("LIBRARY", "Library Management"),
                    ("PLACEMENT", "Placement Preparation Tracker"),
                ],
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name="internshipenrollment",
            name="readiness_score",
            field=models.PositiveSmallIntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="internshipenrollment",
            name="readiness_completed_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="internshipenrollment",
            name="orientation_completed_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.CreateModel(
            name="InternshipTaskStatus",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("stage", models.CharField(
                    choices=[
                        ("LEARNING", "Learning"),
                        ("BUILDING", "Building"),
                        ("TESTING", "Testing"),
                        ("READY", "Ready to submit"),
                    ],
                    default="LEARNING",
                    max_length=12,
                )),
                ("knowledge_checked", models.BooleanField(default=False)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("day", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="task_statuses", to="academy.internshipday")),
                ("enrollment", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="task_statuses", to="academy.internshipenrollment")),
            ],
        ),
        migrations.AddConstraint(
            model_name="internshiptaskstatus",
            constraint=models.UniqueConstraint(fields=("enrollment", "day"), name="unique_internship_task_status"),
        ),
    ]
