# OJT Manager - Automated Internship & Capstone Tracking System

A centralized Django portal for tracking student OJT hours, daily progress logs,
PDF document submissions, capstone milestones, and faculty supervisor evaluations.

Built as a Web Design final project with a strict separation of concerns between
models (business rules), forms (request validation), views (controllers), and the
presentation layer (Bootstrap 5 + vanilla JS).

---

## Table of contents

1. [Feature overview](#feature-overview)
2. [Roles](#roles)
3. [Tech stack](#tech-stack)
4. [Repository structure](#repository-structure)
5. [Quick start](#quick-start)
6. [Environment variables](#environment-variables)
7. [Demo credentials](#demo-credentials)
8. [URL map](#url-map)
9. [API specification](#api-specification)
10. [Database design (3NF)](#database-design-3nf)
11. [Security controls](#security-controls)
12. [Seed data](#seed-data)
13. [Running the tests](#running-the-tests)
14. [Troubleshooting](#troubleshooting)

---

## Feature overview

**Student Trainee**
- Submit daily task logs with clock-in / clock-out timestamps.
- Rendered hours are computed server-side from the timestamps (never trusted from the client).
- Upload weekly PDF reports and capstone milestone documents.
- Live completion percentage progress bar, charts, and risk status.
- Async search/filter and inline deletion of pending logs and submissions.

**Faculty Advisor / Industry Mentor**
- Review daily logs and approve or reject rendered hours with remarks.
- Grade weekly reports and capstone milestones (score + feedback).
- Live async student tracker with text search and risk-status filtering.
- Dashboard charts for approved hours per student and risk distribution.

**Core technical highlights**
- Secure file upload validation: extension whitelist, declared MIME check, PDF
  magic-byte inspection (`%PDF-`), empty-file rejection, and a 5 MB size cap.
- Automated hour aggregation through the Django ORM (`SUM` over approved logs).
- Custom RBAC middleware: unauthenticated users are redirected, wrong-role users get HTTP 403.
- Protected media downloads (uploads are never served directly from `/media/`).

---

## Roles

| Role | Model value | Access namespace |
|------|-------------|------------------|
| Student Trainee | `STUDENT` | `/student/...` |
| Faculty Advisor / Industry Mentor | `ADVISOR` | `/advisor/...` |
| Administrator | `ADMIN` / superuser | `/django-admin/`, all namespaces |

Advisor accounts are provisioned by the coordinator (via the Django admin or
`seed_demo`). Students can self-register.

---

## Tech stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3.12, Django 6.1 |
| Database | MySQL / MariaDB (utf8mb4) |
| ORM | Django ORM (no raw concatenated SQL) |
| Frontend | Bootstrap 5.3 (vendored), vanilla JavaScript (`fetch`) |
| Charts | Chart.js 4 (vendored) |
| Config | `python-dotenv`, `.env` (never committed) |
| Auth | Django auth, PBKDF2 + per-user salt |
| Server | Django development server / WSGI |

Bootstrap and Chart.js are vendored under `static/`, so the UI works offline.

---

## Repository structure

```
final_project/
├── backend/
│   ├── app/                     # Models, views, forms, middleware, APIs
│   │   ├── management/commands/seed_demo.py
│   │   ├── migrations/
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── context_processors.py
│   │   ├── forms.py
│   │   ├── middleware.py        # Custom RBAC middleware
│   │   ├── models.py            # 3NF schema + hour/risk business rules
│   │   ├── tests.py             # 22 automated tests
│   │   ├── urls.py
│   │   ├── validators.py        # PDF MIME/size/magic-byte validation
│   │   └── views.py             # Controllers + JSON APIs
│   ├── config/                  # Settings, routing, WSGI/ASGI
│   └── manage.py
├── static/
│   ├── css/                     # Bootstrap + custom overrides
│   └── js/                      # fetch operations, charts, validation
├── templates/                   # Bootstrap 5 responsive templates
├── docs/                        # ERD, SRS, API specification
├── media/                       # Uploaded PDFs (gitignored, protected)
├── .env.example                 # Environment template (no secrets)
├── .gitignore
├── database_seed.sql            # MySQL dump of the seeded database
├── requirements.txt
└── README.md
```

---

## Quick start

### 1. Prerequisites

- Python 3.12+
- MySQL 8+ or MariaDB 10.4+
- pip

### 2. Install dependencies

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Create the database and application user

Run as a MySQL administrator (adjust host/port to your install):

```sql
CREATE DATABASE ojt_manager CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'ojt_user'@'127.0.0.1' IDENTIFIED BY 'change-me-strong-password';
GRANT ALL PRIVILEGES ON ojt_manager.* TO 'ojt_user'@'127.0.0.1';
GRANT ALL PRIVILEGES ON test_ojt_manager.* TO 'ojt_user'@'127.0.0.1';
FLUSH PRIVILEGES;
```

> The `test_ojt_manager` grant is only needed if you run the automated test suite.

### 4. Configure the environment

```powershell
Copy-Item .env.example .env
# then edit .env with your DB credentials and a fresh DJANGO_SECRET_KEY
```

Generate a secret key:

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### 5. Migrate and seed

```powershell
Set-Location backend
python manage.py migrate
python manage.py seed_demo
```

### 6. Run

```powershell
python manage.py runserver
```

Open <http://127.0.0.1:8000/>.

---

## Environment variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `DJANGO_SECRET_KEY` | Django cryptographic secret | long random string |
| `DJANGO_DEBUG` | Debug flag (`True` in dev, `False` in prod) | `True` |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated allowed hosts | `127.0.0.1,localhost` |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Trusted origins for CSRF | `http://127.0.0.1:8000` |
| `DB_NAME` | Database name | `ojt_manager` |
| `DB_USER` | Database user | `ojt_user` |
| `DB_PASSWORD` | Database password | (secret) |
| `DB_HOST` | Database host | `127.0.0.1` |
| `DB_PORT` | Database port | `3306` |

`.env` is listed in `.gitignore`. Only `.env.example` is committed.

---

## Demo credentials

Created by `python manage.py seed_demo`:

| Role | Username | Password |
|------|----------|----------|
| Administrator | `admin` | `Admin#2026` |
| Advisor (2 students) | `advisor1` | `Advisor#2026` |
| Advisor (2 students) | `advisor2` | `Advisor#2026` |
| Student trainee | `student1` | `Student#2026` |
| Student trainee | `student2` | `Student#2026` |
| Student trainee | `student3` | `Student#2026` |
| Student trainee | `student4` | `Student#2026` |

> These are demo-only credentials. Change them before any real deployment.

Seeded data demonstrates all risk levels (low, medium, high) and pending,
approved, and rejected logs.

---

## URL map

| URL | Method | Access | Purpose |
|-----|--------|--------|---------|
| `/` | GET | Public | Landing page / role redirect |
| `/login/` | GET, POST | Public | Sign in |
| `/register/` | GET, POST | Public | Student self-registration |
| `/logout/` | POST | Auth | Sign out (CSRF protected) |
| `/health/` | GET | Public | Health check JSON |
| `/student/` | GET | Student | Dashboard |
| `/student/logs/` | GET, POST | Student | Daily log list + create |
| `/student/submissions/` | GET, POST | Student | Upload/list documents |
| `/student/profile/` | GET | Student | Placement profile |
| `/advisor/` | GET | Advisor | Advisor dashboard |
| `/advisor/students/` | GET | Advisor | Async student tracker |
| `/advisor/logs/` | GET | Advisor | Log review queue |
| `/advisor/submissions/` | GET | Advisor | Submission grading queue |
| `/django-admin/` | GET | Admin | Django admin |

---

## API specification

All JSON APIs return `{"ok": true, ...}` on success. Errors return a JSON body
with `"ok": false` and an HTTP error status. Write requests require a valid CSRF
token in the `X-CSRFToken` header.

| Endpoint | Method | Role | Description |
|----------|--------|------|-------------|
| `/student/api/dashboard/` | GET | Student | Progress, log counts, weekly series |
| `/student/api/logs/` | GET | Student | Filtered logs (`status`, `q`) |
| `/student/api/logs/<id>/delete/` | DELETE | Student (owner) | Delete a pending log |
| `/student/api/submissions/<id>/delete/` | DELETE | Student (owner) | Delete a pending submission |
| `/advisor/api/dashboard/` | GET | Advisor | Hours per student + risk distribution |
| `/advisor/api/students/` | GET | Advisor | Async search/risk/program filter |
| `/advisor/api/logs/<id>/review/` | POST | Advisor | Approve/reject a pending log |
| `/advisor/api/submissions/<id>/grade/` | POST | Advisor | Approve/reject + score a submission |
| `/submissions/<id>/detail/` | GET | Owner/advisor | Submission metadata for modals |
| `/submissions/<id>/download/` | GET | Owner/advisor | Protected PDF download |

### Example: review a daily log

```http
POST /advisor/api/logs/42/review/
Content-Type: application/json
X-CSRFToken: <csrf-token>
Accept: application/json

{"action": "approve", "remarks": "Verified against mentor endorsement."}
```

```json
{
  "ok": true,
  "log": {
    "id": 42,
    "work_date": "2026-12-01",
    "hours": 8.5,
    "status": "APPROVED",
    "status_label": "Approved",
    "reviewed_by": "Maria Santos",
    "can_delete": false
  }
}
```

### Example: grade a submission

```http
POST /advisor/api/submissions/7/grade/
Content-Type: application/json
X-CSRFToken: <csrf-token>

{"action": "approve", "score": 92.5, "feedback": "Excellent documentation."}
```

### Example: filtered student tracker

```http
GET /advisor/api/students/?q=student&risk=high
```

```json
{
  "ok": true,
  "count": 1,
  "students": [
    {
      "id": 3,
      "student_number": "2022-00125",
      "name": "Miguel Torres",
      "program": "BS Information Systems",
      "company": "Summit Health Systems",
      "approved_hours": 76.5,
      "required_hours": 486,
      "percent": 15.74,
      "expected_hours": 151.2,
      "pending_logs": 2,
      "risk": "high",
      "risk_label": "High"
    }
  ],
  "programs": ["BS Computer Science", "BS Information Systems", "BS Information Technology"]
}
```

See `docs/API.md` for the full contract, validation rules, and status codes.

---

## Database design (3NF)

Four tables, each in Third Normal Form:

| Table | Primary key | Foreign keys | Purpose |
|-------|-------------|--------------|---------|
| `app_user` | `id` | — | Auth + `role` discriminator |
| `app_studentprofile` | `user_id` (1:1) | `user_id`, `advisor_id` | Placement record |
| `app_dailylog` | `id` | `student_id`, `reviewed_by_id` | Daily hours + tasks |
| `app_submission` | `id` | `student_id`, `reviewed_by_id` | PDF reports/milestones |

Normalisation notes:

- Every table has a single-column primary key.
- Reviewer data is referenced through `reviewed_by` foreign keys, never duplicated.
- Logs and submissions are child tables: no repeating groups in the profile row.
- Derived values (`hours_rendered`, aggregates, progress, risk) are computed in
  the ORM, not stored redundantly.
- Explicit indexes support the hot paths:
  `(student, status)`, `(student, work_date)`, `(advisor)`, `(kind, status)`, `(status)`.
- Check constraints enforce `clock_out > clock_in`, `end_date > start_date`, and
  positive required hours.
- A unique constraint prevents two logs for the same student/date and duplicate
  weekly report numbers.

The full ER diagram is in [`docs/ERD.md`](docs/ERD.md).

---

## Security controls

| Requirement | Implementation |
|-------------|----------------|
| Password hashing | Django PBKDF2 with per-user salt; plaintext never stored |
| RBAC | `app/middleware.py` enforces namespace-to-role mapping; 302 for anonymous, 403 for wrong role |
| CSRF | Django CSRF middleware; every AJAX write sends `X-CSRFToken`; test coverage included |
| XSS | Django template autoescaping; JS renders data with `textContent`/`escapeHtml`; no unescaped DOM injection |
| Upload validation | Extension whitelist + declared MIME + `%PDF-` magic bytes + 5 MB cap + empty-file check |
| Protected uploads | Files are stored in `media/` but only served through an ownership-checked download view with `nosniff` |
| SQL injection | Django ORM / parameterised queries only; no raw concatenated SQL |
| Secrets | `.env` loaded via python-dotenv, gitignored; `.env.example` has placeholders |
| Transport hardening | Secure cookies/HSTS enabled automatically when `DJANGO_DEBUG=False` |
| Open redirect | `next` parameter validated with `url_has_allowed_host_and_scheme` |
| Clickjacking | `X-Frame-Options: DENY` |
| Abuse limits | Upload size limits and a 16-hour cap per daily log |

---

## Seed data

Two options:

1. **Recommended** - run the idempotent management command:

   ```powershell
   python manage.py seed_demo            # upsert demo data
   python manage.py seed_demo --fresh    # wipe app data, then seed
   ```

2. **Raw SQL dump** - import `database_seed.sql` into an empty `ojt_manager`
   database (it includes the schema, seed rows, and PBKDF2 password hashes):

   ```powershell
   mysql -u root -p ojt_manager < database_seed.sql
   ```

The seed command also writes real, valid PDF files for demo submissions under
`media/submissions/`.

---

## Running the tests

```powershell
Set-Location backend
python manage.py test -v 2
```

The suite covers:

- Hour calculation from timestamps and approved-only progress aggregation.
- Risk status computation.
- RBAC redirects (302) and wrong-role 403s, including JSON APIs.
- PDF validation: valid file, fake PDF, wrong extension, oversized file.
- Advisor review and grading APIs, ownership scoping, and state transitions.
- CSRF rejection without a token and success with a token.
- HTML escaping of user-supplied task text (XSS).
- Protected submission detail access.

---

## Troubleshooting

**`Can't connect to MySQL server on '127.0.0.1'`**
Check the port in `.env`. XAMPP MariaDB often uses `3306`; a standalone MariaDB
service may use another port (this machine uses `3309`). Also confirm the service
is running.

**`Access denied for user 'ojt_user'`**
Re-run the `GRANT` statements for the exact host (`localhost` and/or `127.0.0.1`).

**`django.db.utils.OperationalError: (1045)`**
The password in `.env` does not match the MySQL user. Update `.env` (never commit it).

**Tests fail creating `test_ojt_manager`**
Grant the test database privileges shown in the quick start.

**Uploads fail in production**
Ensure `media/` is writable by the application user. In production, front the
download view with HTTPS and a reverse proxy; never expose `media/` directly.

**Static files missing in production**
Run `python manage.py collectstatic` and serve `staticfiles/` from the web server.
