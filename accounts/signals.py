from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import StudentProfile


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_or_save_student_profile(sender, instance, created, **kwargs):
    if created:
        StudentProfile.objects.create(
            user=instance,
            full_name=instance.get_full_name() or instance.username,
        )