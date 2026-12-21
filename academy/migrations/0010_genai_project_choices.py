from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("academy", "0009_mentor_questions")]

    operations = [
        migrations.AlterField(
            model_name="internshipenrollment",
            name="project_choice",
            field=models.CharField(
                blank=True,
                choices=[
                    ("OPPORTUNITY", "Opportunity Tracker"),
                    ("EXPENSE", "Expense Tracker"),
                    ("LIBRARY", "Library Management"),
                    ("PLACEMENT", "Placement Preparation Tracker"),
                    ("AI_CHATBOT", "Student Support Chatbot"),
                    ("RESUME_AI", "AI Resume Analyser"),
                    ("DOC_QA", "Document Question Answering"),
                    ("STUDY_AI", "AI Study Assistant"),
                ],
                max_length=20,
            ),
        ),
    ]
