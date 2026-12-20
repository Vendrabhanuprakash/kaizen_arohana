from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("academy", "0006_initial_admission_prices")]
    operations = [
        migrations.RemoveConstraint(model_name="internshippayment", name="unique_student_internship_payment"),
        migrations.AlterField(
            model_name="internshippayment", name="status",
            field=models.CharField(max_length=15, default="PENDING", choices=[
                ("PENDING", "Pending"), ("PAID", "Paid"), ("REDEEMED", "Redeemed"),
                ("REFUNDED", "Refunded — review"), ("SUPERSEDED", "Replaced checkout"),
                ("DUPLICATE", "Duplicate capture — review"),
            ]),
        ),
        migrations.AddConstraint(
            model_name="internshippayment",
            constraint=models.UniqueConstraint(fields=["student", "track"], condition=models.Q(status="PENDING"), name="unique_pending_internship_payment"),
        ),
    ]
