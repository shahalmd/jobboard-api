"""
seed_data.py — Run this to populate the DB with sample data
Usage: python seed_data.py
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'jobboard.settings')
django.setup()

from accounts.models import User, EmployerProfile, JobSeekerProfile
from jobs.models import Job, Category
from applications.models import Application

print("🌱 Seeding database...")

# ── Admin ────────────────────────────────────────────────────────────────────
if not User.objects.filter(email='admin@jobboard.com').exists():
    User.objects.create_superuser(
        email='admin@jobboard.com',
        full_name='Super Admin',
        password='Admin@1234'
    )
    print("✅ Admin created: admin@jobboard.com / Admin@1234")

# ── Categories ───────────────────────────────────────────────────────────────
categories = [
    ('Python / Backend', 'python-backend'),
    ('Frontend',         'frontend'),
    ('Data Science',     'data-science'),
    ('DevOps / Cloud',   'devops-cloud'),
    ('Mobile',           'mobile'),
    ('Design / UI',      'design-ui'),
]
cat_objects = {}
for name, slug in categories:
    cat, _ = Category.objects.get_or_create(name=name, slug=slug)
    cat_objects[slug] = cat
print(f"✅ {len(categories)} categories created")

# ── Employer ─────────────────────────────────────────────────────────────────
employer, created = User.objects.get_or_create(
    email='hr@techcorp.com',
    defaults={'full_name': 'TechCorp HR', 'role': 'employer'}
)
if created:
    employer.set_password('Employer@1234')
    employer.save()
    EmployerProfile.objects.create(
        user=employer,
        company_name='TechCorp Solutions',
        company_website='https://techcorp.example.com',
        industry='Software Development',
        company_size='500-1000',
        location='Bengaluru, India',
        description='Leading software solutions provider in India.',
    )
    print("✅ Employer created: hr@techcorp.com / Employer@1234")

# ── Job Seeker ───────────────────────────────────────────────────────────────
seeker, created = User.objects.get_or_create(
    email='priya@gmail.com',
    defaults={'full_name': 'Priya Sharma', 'role': 'job_seeker'}
)
if created:
    seeker.set_password('Seeker@1234')
    seeker.save()
    JobSeekerProfile.objects.create(
        user=seeker,
        skills='Python, Django, REST API, PostgreSQL, Docker',
        experience_yrs=1,
        education='B.Tech Computer Science, VTU 2024',
        linkedin_url='https://linkedin.com/in/priyasharma',
        github_url='https://github.com/priyasharma',
        expected_salary=600000,
    )
    print("✅ Job Seeker created: priya@gmail.com / Seeker@1234")

# ── Sample Jobs ──────────────────────────────────────────────────────────────
sample_jobs = [
    {
        'title': 'Python Backend Developer Intern',
        'description': 'Join our backend team to build scalable REST APIs using Django and PostgreSQL. You will work on real production systems serving millions of users.',
        'requirements': 'Knowledge of Python\nDjango basics\nSQL fundamentals\nGit version control',
        'responsibilities': 'Build and maintain REST APIs\nWrite unit tests\nParticipate in code reviews',
        'job_type': 'internship',
        'experience': 'fresher',
        'location': 'Bengaluru, India',
        'is_remote': False,
        'skills_required': 'Python, Django, REST API, PostgreSQL, Git',
        'salary_min': 15000,
        'salary_max': 25000,
        'category': cat_objects['python-backend'],
        'vacancies': 3,
    },
    {
        'title': 'Junior Django Developer',
        'description': 'We are looking for a junior Django developer to join our growing team. This is a full-time remote role.',
        'requirements': 'Django 4+\nDRF (Django REST Framework)\nBasic understanding of Docker\nFamiliarity with CI/CD',
        'responsibilities': 'Develop new features\nOptimize database queries\nMaintain API documentation',
        'job_type': 'full_time',
        'experience': 'junior',
        'location': 'Remote, India',
        'is_remote': True,
        'skills_required': 'Python, Django, DRF, Docker, PostgreSQL',
        'salary_min': 600000,
        'salary_max': 900000,
        'category': cat_objects['python-backend'],
        'vacancies': 2,
    },
    {
        'title': 'Data Science Intern',
        'description': 'Exciting opportunity to work with our data team on ML models and data pipelines.',
        'requirements': 'Python (NumPy, Pandas)\nBasic ML knowledge\nJupyter Notebooks\nSQL',
        'responsibilities': 'Data cleaning and preprocessing\nModel training and evaluation\nCreate dashboards',
        'job_type': 'internship',
        'experience': 'fresher',
        'location': 'Hyderabad, India',
        'is_remote': False,
        'skills_required': 'Python, Pandas, NumPy, Scikit-learn, SQL',
        'salary_min': 20000,
        'salary_max': 30000,
        'category': cat_objects['data-science'],
        'vacancies': 2,
    },
]

for job_data in sample_jobs:
    if not Job.objects.filter(title=job_data['title'], employer=employer).exists():
        Job.objects.create(employer=employer, **job_data)

print(f"✅ {len(sample_jobs)} sample jobs created")
print("\n🎉 Database seeded successfully!")
print("\n─── Login Credentials ───────────────────────────────")
print("Admin:     admin@jobboard.com  / Admin@1234")
print("Employer:  hr@techcorp.com     / Employer@1234")
print("Seeker:    priya@gmail.com     / Seeker@1234")
print("Admin URL: http://127.0.0.1:8000/admin/")
print("API URL:   http://127.0.0.1:8000/api/")
