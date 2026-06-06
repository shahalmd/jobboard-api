"""
applications/models.py — Job Application Model
"""
from django.db import models
from django.conf import settings
from jobs.models import Job


class Application(models.Model):
    STATUS_CHOICES = [
        ('applied',    'Applied'),
        ('reviewing',  'Under Review'),
        ('shortlisted','Shortlisted'),
        ('interview',  'Interview Scheduled'),
        ('offered',    'Offer Extended'),
        ('rejected',   'Rejected'),
        ('withdrawn',  'Withdrawn'),
    ]

    applicant    = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='applications'
    )
    job          = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='applications')
    status       = models.CharField(max_length=20, choices=STATUS_CHOICES, default='applied')

    # Application content
    cover_letter = models.TextField(blank=True)
    resume       = models.FileField(upload_to='applications/resumes/', blank=True, null=True)

    # Employer notes (internal)
    employer_notes = models.TextField(blank=True)

    # Timestamps
    applied_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('applicant', 'job')  # One application per job per user
        ordering = ['-applied_at']

    def __str__(self):
        return f"{self.applicant.full_name} → {self.job.title} [{self.status}]"


class Interview(models.Model):
    """Track interview schedules for shortlisted applicants."""
    MODE_CHOICES = [
        ('online',     'Online'),
        ('in_person',  'In Person'),
        ('phone',      'Phone Call'),
    ]

    application     = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='interviews')
    scheduled_at    = models.DateTimeField()
    mode            = models.CharField(max_length=20, choices=MODE_CHOICES, default='online')
    meeting_link    = models.URLField(blank=True)
    location        = models.CharField(max_length=200, blank=True)
    notes           = models.TextField(blank=True)
    created_at      = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['scheduled_at']

    def __str__(self):
        return f"Interview for {self.application} on {self.scheduled_at}"
