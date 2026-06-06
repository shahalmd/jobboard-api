"""
accounts/models.py — Custom User Model
Roles: job_seeker | employer | admin
"""
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.db import models


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email is required')
        email = self.normalize_email(email)
        user  = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff',     True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role',         'admin')
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = [
        ('job_seeker', 'Job Seeker'),
        ('employer',   'Employer'),
        ('admin',      'Admin'),
    ]

    email        = models.EmailField(unique=True)
    full_name    = models.CharField(max_length=150)
    role         = models.CharField(max_length=20, choices=ROLE_CHOICES, default='job_seeker')
    phone        = models.CharField(max_length=15, blank=True)
    profile_pic  = models.ImageField(upload_to='profiles/', blank=True, null=True)
    bio          = models.TextField(blank=True)
    is_active    = models.BooleanField(default=True)
    is_staff     = models.BooleanField(default=False)
    date_joined  = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD  = 'email'
    REQUIRED_FIELDS = ['full_name']

    objects = UserManager()

    class Meta:
        verbose_name        = 'User'
        verbose_name_plural = 'Users'
        ordering            = ['-date_joined']

    def __str__(self):
        return f"{self.full_name} ({self.role})"

    @property
    def is_employer(self):
        return self.role == 'employer'

    @property
    def is_job_seeker(self):
        return self.role == 'job_seeker'


class EmployerProfile(models.Model):
    user             = models.OneToOneField(User, on_delete=models.CASCADE, related_name='employer_profile')
    company_name     = models.CharField(max_length=200)
    company_website  = models.URLField(blank=True)
    company_logo     = models.ImageField(upload_to='logos/', blank=True, null=True)
    industry         = models.CharField(max_length=100, blank=True)
    company_size     = models.CharField(max_length=50, blank=True)
    description      = models.TextField(blank=True)
    location         = models.CharField(max_length=100, blank=True)
    founded_year     = models.PositiveIntegerField(blank=True, null=True)

    def __str__(self):
        return self.company_name


class JobSeekerProfile(models.Model):
    user           = models.OneToOneField(User, on_delete=models.CASCADE, related_name='seeker_profile')
    resume         = models.FileField(upload_to='resumes/', blank=True, null=True)
    skills         = models.TextField(help_text='Comma-separated skills', blank=True)
    experience_yrs = models.PositiveIntegerField(default=0)
    education      = models.CharField(max_length=200, blank=True)
    linkedin_url   = models.URLField(blank=True)
    github_url     = models.URLField(blank=True)
    expected_salary= models.PositiveIntegerField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.full_name}'s Profile"

    def skills_list(self):
        return [s.strip() for s in self.skills.split(',') if s.strip()]
