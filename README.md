# 🧑‍💼 JobBoard API

A production-ready Job Board REST API built with **Django REST Framework**, **JWT Authentication**, and **SQLite**. Designed for freshers learning backend development.

---

## 🏗️ Project Structure

```
jobboard_api/
├── manage.py
├── requirements.txt
├── seed_data.py              ← Populate sample data
│
├── jobboard/                 ← Project config
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── accounts/                 ← User auth & profiles
│   ├── models.py             (User, EmployerProfile, JobSeekerProfile)
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   └── admin.py
│
├── jobs/                     ← Job listings
│   ├── models.py             (Job, Category, SavedJob)
│   ├── serializers.py
│   ├── views.py
│   ├── filters.py            (Advanced filtering)
│   ├── permissions.py        (Role-based access)
│   ├── urls.py
│   └── admin.py
│
└── applications/             ← Apply & track
    ├── models.py             (Application, Interview)
    ├── serializers.py
    ├── views.py
    ├── urls.py
    └── admin.py
```

---

## ⚡ Quick Setup

### 1. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run Migrations
```bash
python manage.py makemigrations accounts
python manage.py makemigrations jobs
python manage.py makemigrations applications
python manage.py migrate
```

### 4. Seed Sample Data
```bash
python seed_data.py
```

### 5. Start Server
```bash
python manage.py runserver
```

🎉 API running at: **http://127.0.0.1:8000/**
🛠️ Admin panel at: **http://127.0.0.1:8000/admin/**

---

## 🔑 Login Credentials (after seed)

| Role     | Email                 | Password      |
|----------|-----------------------|---------------|
| Admin    | admin@jobboard.com    | Admin@1234    |
| Employer | hr@techcorp.com       | Employer@1234 |
| Seeker   | priya@gmail.com       | Seeker@1234   |

---

## 📡 API Endpoints

### 🔐 Authentication

| Method | Endpoint                      | Description                  | Auth |
|--------|-------------------------------|------------------------------|------|
| POST   | `/api/auth/login/`            | Login → get JWT tokens        | ❌   |
| POST   | `/api/auth/refresh/`          | Refresh access token          | ❌   |
| POST   | `/api/auth/logout/`           | Blacklist refresh token       | ✅   |

### 👤 Accounts

| Method | Endpoint                      | Description                  | Auth |
|--------|-------------------------------|------------------------------|------|
| POST   | `/api/accounts/register/`     | Register (seeker/employer)    | ❌   |
| GET/PUT| `/api/accounts/me/`           | View/update own profile       | ✅   |
| GET/PUT| `/api/accounts/me/employer/`  | Employer company profile      | ✅   |
| GET/PUT| `/api/accounts/me/seeker/`    | Job seeker resume/skills      | ✅   |
| POST   | `/api/accounts/me/change-password/` | Change password         | ✅   |

### 💼 Jobs

| Method | Endpoint                    | Description                   | Auth        |
|--------|-----------------------------|-------------------------------|-------------|
| GET    | `/api/jobs/`                | List all active jobs          | ❌          |
| POST   | `/api/jobs/`                | Post a new job                | Employer ✅ |
| GET    | `/api/jobs/<id>/`           | Job detail (+ view count)     | ❌          |
| PUT    | `/api/jobs/<id>/`           | Update job                    | Owner ✅    |
| DELETE | `/api/jobs/<id>/`           | Delete job                    | Owner ✅    |
| GET    | `/api/jobs/my/`             | My posted jobs                | Employer ✅ |
| GET/POST/DELETE | `/api/jobs/saved/` | Save / unsave jobs           | Seeker ✅   |
| GET    | `/api/jobs/stats/`          | Public stats                  | ❌          |
| GET    | `/api/jobs/categories/`     | List categories               | ❌          |

#### 🔍 Job Search & Filter Query Params

```
GET /api/jobs/?search=python&job_type=internship&experience=fresher&is_remote=true
GET /api/jobs/?location=Bengaluru&salary_min=500000&ordering=-posted_at
GET /api/jobs/?category=1&posted_after=2026-01-01
```

### 📋 Applications

| Method  | Endpoint                          | Description                  | Auth        |
|---------|-----------------------------------|------------------------------|-------------|
| POST    | `/api/applications/apply/`        | Apply for a job               | Seeker ✅   |
| GET     | `/api/applications/mine/`         | My applications               | Seeker ✅   |
| GET     | `/api/applications/mine/<id>/`    | Application detail            | Seeker ✅   |
| DELETE  | `/api/applications/mine/<id>/`    | Withdraw application          | Seeker ✅   |
| GET     | `/api/applications/job/<job_id>/` | All applicants for a job      | Employer ✅ |
| PATCH   | `/api/applications/<id>/status/`  | Update application status     | Employer ✅ |
| GET/POST| `/api/applications/<id>/interview/`| Schedule interview           | Employer ✅ |

---

## 🔄 Application Status Flow

```
applied → reviewing → shortlisted → interview → offered
                                              ↘ rejected
(any stage) → withdrawn  (by seeker)
```

---

## 💡 Sample API Calls (curl)

### Register as Job Seeker
```bash
curl -X POST http://localhost:8000/api/accounts/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "full_name": "John Doe",
    "role": "job_seeker",
    "password": "Test@1234",
    "password2": "Test@1234"
  }'
```

### Login & Get Token
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email": "priya@gmail.com", "password": "Seeker@1234"}'
```

### Search Jobs
```bash
curl "http://localhost:8000/api/jobs/?search=python&experience=fresher&is_remote=true"
```

### Apply for a Job
```bash
curl -X POST http://localhost:8000/api/applications/apply/ \
  -H "Authorization: Bearer <your_access_token>" \
  -H "Content-Type: application/json" \
  -d '{"job": 1, "cover_letter": "I am passionate about Python development..."}'
```

### Update Application Status (Employer)
```bash
curl -X PATCH http://localhost:8000/api/applications/1/status/ \
  -H "Authorization: Bearer <employer_access_token>" \
  -H "Content-Type: application/json" \
  -d '{"status": "shortlisted", "employer_notes": "Strong Python fundamentals"}'
```

---

## 🧑‍💻 Tech Stack

| Layer        | Technology                        |
|--------------|-----------------------------------|
| Framework    | Django 4.2 + Django REST Framework|
| Auth         | JWT (djangorestframework-simplejwt)|
| Database     | SQLite (dev) / PostgreSQL (prod)  |
| Filtering    | django-filter                     |
| CORS         | django-cors-headers               |
| Admin        | Django Admin (customized)         |

---

## 🚀 Next Steps to Impress Google

1. **Add Swagger docs** → `drf-yasg` or `drf-spectacular`
2. **Write unit tests** → `pytest-django`
3. **Add email notifications** → Django email + Celery
4. **Deploy** → Railway / Render / AWS EC2
5. **Switch to PostgreSQL** for production
6. **Add Redis caching** for job listings
7. **Push to GitHub** with a good README
