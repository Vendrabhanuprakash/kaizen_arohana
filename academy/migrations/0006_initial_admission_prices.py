from django.db import migrations

def prices(apps, schema_editor):
    Track = apps.get_model("academy", "InternshipTrack")
    for weeks, amount in [(8, 50), (12, 100), (16, 150)]:
        Track.objects.filter(slug=f"python-full-stack-{weeks}w").update(enrollment_price_inr=amount)
    Track.objects.filter(slug="test-internship-1w").update(enrollment_price_inr=50)

class Migration(migrations.Migration):
    dependencies = [("academy", "0005_internshiptrack_enrollment_price_inr_and_more")]
    operations = [migrations.RunPython(prices, migrations.RunPython.noop)]
