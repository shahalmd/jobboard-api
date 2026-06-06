"""
jobs/models.py — Job Posting Model
"""
from django.db import models
from django.conf import settings


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        return self.name


class Job(models.Model):
    JOB_TYPE_CHOICES = [
        ('full_time',  'Full Time'),
        ('part_time',  'Part Time'),
        ('contract',   'Contract'),
        ('internship', 'Internship'),
        ('freelance',  'Freelance'),
        ('remote',     'Remote'),
    ]

    EXPERIENCE_CHOICES = [
        ('fresher',    'Fresher (0-1 yr)'),
        ('junior',     'Junior (1-3 yrs)'),
        ('mid',        'Mid (3-5 yrs)'),
        ('senior',     'Senior (5+ yrs)'),
        ('lead',       'Lead / Manager'),
    ]

    STATUS_CHOICES = [
        ('active',    'Active'),
        ('closed',    'Closed'),
        ('paused',    'Paused'),
        ('draft',     'Draft'),
    ]

    # Ownership
    employer       = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='jobs',
        limit_choices_to={'role': 'employer'}
    )
    category       = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='jobs')

    # Core fields
    title          = models.CharField(max_length=200)
    description    = models.TextField()
    requirements   = models.TextField(help_text='List requirements, one per line')
    responsibilities = models.TextField(blank=True)

    # Details
    job_type       = models.CharField(max_length=20, choices=JOB_TYPE_CHOICES, default='full_time')
    experience     = models.CharField(max_length=20, choices=EXPERIENCE_CHOICES, default='fresher')
    location       = models.CharField(max_length=150)
    is_remote      = models.BooleanField(default=False)
    skills_required= models.TextField(help_text='Comma-separated skills')
    salary_min     = models.PositiveIntegerField(blank=True, null=True)
    salary_max     = models.PositiveIntegerField(blank=True, null=True)
    salary_currency= models.CharField(max_length=10, default='INR')

    # Meta
    status         = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')
    vacancies      = models.PositiveIntegerField(default=1)
    deadline       = models.DateField(blank=True, null=True)
    posted_at      = models.DateTimeField(auto_now_add=True)
    updated_at     = models.DateTimeField(auto_now=True)
    views          = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-posted_at']

    def __str__(self):
        return f"{self.title} @ {self.employer}"

    @property
    def salary_range(self):
        if self.salary_min and self.salary_max:
            return f"{self.salary_currency} {self.salary_min:,} – {self.salary_max:,}"
        return 'Not disclosed'

    def skills_list(self):
        return [s.strip() for s in self.skills_required.split(',') if s.strip()]


class SavedJob(models.Model):
    """Job seekers can bookmark/save jobs."""
    user     = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='saved_jobs')
    job      = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='saved_by')
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'job')
        ordering = ['-saved_at']

    def __str__(self):
        return f"{self.user} saved {self.job.title}"
