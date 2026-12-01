from django.conf import settings
from django.db import models


class StudentProfile(models.Model):
    YEAR_CHOICES = [
        ("1", "1st Year B.Tech / B.E."),
        ("2", "2nd Year B.Tech / B.E."),
        ("3", "3rd Year B.Tech / B.E."),
        ("4", "4th Year B.Tech / B.E."),
        ("DIPLOMA", "Diploma / Polytechnic"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    full_name = models.CharField(
        max_length=150,
        help_text="Exact name as it should appear on Offer Letters & Certificates.",
    )
    college_name = models.CharField(max_length=200, blank=True)
    roll_number = models.CharField(
        max_length=50,
        blank=True,
        help_text="College Hall Ticket / Roll Number for academic verification.",
    )
    branch = models.CharField(
        max_length=100,
        blank=True,
        help_text="e.g., CSE, AIML, IT, ECE, EEE, Mechanical",
    )
    year_of_study = models.CharField(
        max_length=10,
        choices=YEAR_CHOICES,
        default="3",
    )
    github_username = models.CharField(max_length=80, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def is_internship_ready(self):
        """Checks if the student filled the academic details needed for an Offer Letter."""
        return bool(self.full_name and self.college_name and self.roll_number and self.branch)

    def __str__(self):
        return f"{self.full_name} ({self.roll_number or self.user.username})"