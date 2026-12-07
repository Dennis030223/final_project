# Software Requirements Specification (SRS)

**Project:** Automated Internship & Capstone Tracking System (OJT Manager)
**Document version:** 1.0
**Course:** Web Design - Final Project
**Status:** Implemented

---

## 1. Introduction

### 1.1 Purpose

This document specifies the functional and non-functional requirements for the
OJT Manager, a web application that centralizes student internship hours, daily
progress logs, document submissions, and faculty supervisor evaluations.

### 1.2 Scope

The system supports two operational roles:

- **Student Trainee** - records daily attendance, task narratives, and document uploads.
- **Faculty Advisor / Industry Mentor** - reviews logs, approves rendered hours,
  grades submissions, and monitors at-risk students.

An administrator role uses the Django admin for account and data management.
The system does not perform payroll, biometric device integration, or official
transcript generation.

### 1.3 Definitions

| Term | Meaning |
|------|---------|
| OJT | On-the-Job Training (internship) |
| Rendered hours | Hours computed from a log's clock-in and clock-out timestamps |
| Approved hours | Rendered hours on logs approved by an advisor |
| Risk status | Low/medium/high flag comparing approved hours against the expected pace |
| Milestone | A capstone deliverable graded by the advisor |
| RBAC | Role-Based Access Control |

---

## 2. Overall description

### 2.1 Product perspective

OJT Manager is a server-rendered Django application with asynchronous JSON APIs.
The backend owns all business rules (hour computation, aggregation, risk, upload
validation). The frontend consumes JSON via `fetch()` and renders with Bootstrap 5.

### 2.2 User classes and characteristics

| Actor | Description | Technical skill |
|-------|-------------|-----------------|
| Student Trainee | Records OJT activity and uploads reports | Basic web user |
| Faculty Advisor | Supervises advisees and evaluates output | Basic web user |
| Administrator | Provisions accounts and audits data | Advanced |

### 2.3 Operating environment

- Server: Python 3.12+, Django 6.1, WSGI server.
- Database: MySQL 8+ / MariaDB 10.4+ with `utf8mb4`.
- Client: modern evergreen browser (Chrome, Edge, Firefox, Safari).
- Viewports: desktop >= 1200px, tablet ~768px, mobile 375px.

### 2.4 Design constraints

- Django ORM only; raw concatenated SQL is prohibited.
- Schema must be in Third Normal Form.
- Custom RBAC middleware is mandatory.
- Secrets must live in `.env` and be excluded from Git.
- Bootstrap 5 responsive grid is mandatory.
- At least three features must use asynchronous `fetch()`.
- At least one interactive Chart.js visualisation fed by a JSON API.
- Dual-layer validation (client + server).
- CSRF, XSS, and password-hashing controls are mandatory.

---

## 3. Functional requirements

### 3.1 Authentication and accounts

| ID | Requirement | Acceptance criteria |
|----|-------------|---------------------|
| FR-AUTH-01 | A student can self-register with account and placement details. | Valid form creates a `STUDENT` user and a 1:1 `StudentProfile`; password is PBKDF2-hashed. |
| FR-AUTH-02 | Any user can sign in with username and password. | Valid credentials start a session and redirect to the role dashboard; invalid credentials show a generic error. |
| FR-AUTH-03 | A user can sign out. | POST `/logout/` destroys the session and redirects to login. |
| FR-AUTH-04 | Unauthenticated access to a protected namespace redirects to login. | `GET /student/` anonymously returns 302 to `/login/?next=...`. |
| FR-AUTH-05 | Wrong-role access returns HTTP 403. | Logged-in student requesting `/advisor/` receives 403 (HTML or JSON). |

### 3.2 Student trainee

| ID | Requirement | Acceptance criteria |
|----|-------------|---------------------|
| FR-STU-01 | Submit a daily task log with date, clock-in, clock-out, and tasks. | Server computes `hours_rendered`; one log per date; log must fall inside the placement period. |
| FR-STU-02 | View own daily logs with status and reviewer remarks. | Lists only the authenticated student's logs. |
| FR-STU-03 | Delete a pending log. | DELETE request removes the row; approved/rejected logs return HTTP 409. |
| FR-STU-04 | Upload a weekly PDF report or milestone document. | PDF only, <= 5 MB, valid `%PDF-` signature; metadata stored. |
| FR-STU-05 | View a live completion percentage progress bar. | Approved hours / required hours, refreshed from `/student/api/dashboard/`. |
| FR-STU-06 | Search/filter own logs asynchronously. | Query by status and text; table updates without page reload. |
| FR-STU-07 | Delete a pending submission. | Row and stored file removed; reviewed submissions return HTTP 409. |

### 3.3 Faculty advisor / industry mentor

| ID | Requirement | Acceptance criteria |
|----|-------------|---------------------|
| FR-ADV-01 | View advisees' pending logs and submissions. | Only students where `advisor = current user` are visible. |
| FR-ADV-02 | Approve or reject a daily log with remarks. | Approve sets status APPROVED, reviewer and timestamp; reject requires remarks. |
| FR-ADV-03 | Grade weekly reports and milestones. | Approve requires a 0-100 score; reject requires feedback; reviewed records are immutable. |
| FR-ADV-04 | Filter advisees by risk status asynchronously. | `GET /advisor/api/students/?risk=high` returns only matching advisees. |
| FR-ADV-05 | Search advisees by name/number/company/program asynchronously. | Debounced fetch updates the table without reload. |
| FR-ADV-06 | View dashboard charts. | Approved hours per student and risk distribution loaded from JSON. |
| FR-ADV-07 | Access a student's logs from the tracker. | Tracker links to `/advisor/logs/?student=<number>` with the filter applied. |

### 3.4 Administrator

| ID | Requirement | Acceptance criteria |
|----|-------------|---------------------|
| FR-ADM-01 | Manage users, profiles, logs, and submissions. | Django admin exposes CRUD with role filters. |
| FR-ADM-02 | Provision advisor accounts. | Admin can create `ADVISOR` users; registration is student-only. |
| FR-ADM-03 | Audit review history. | `reviewed_by` and `reviewed_at` are recorded for logs and submissions. |

### 3.5 Shared / system

| ID | Requirement | Acceptance criteria |
|----|-------------|---------------------|
| FR-SYS-01 | Automated hour aggregation. | Approved totals computed with ORM `SUM`; never accepted from client input. |
| FR-SYS-02 | Risk computation. | Low/medium/high derived from pace ratio, pending logs, rejected submissions. |
| FR-SYS-03 | Protected document download. | Only the owner, their advisor, or an admin can download a submission. |
| FR-SYS-04 | Dual-layer validation. | HTML5/JS feedback plus authoritative Django form validation. |
| FR-SYS-05 | JSON error contract. | Failed API calls return `{ok:false, error:...}` with a correct HTTP status. |

---

## 4. Non-functional requirements

### 4.1 Security (mandatory)

| ID | Requirement |
|----|-------------|
| NFR-SEC-01 | Passwords must be hashed with PBKDF2 + per-user salt. Plaintext is prohibited. |
| NFR-SEC-02 | All state-changing requests must be CSRF-protected; AJAX sends `X-CSRFToken`. |
| NFR-SEC-03 | All rendered output must be escaped; dynamic DOM injection must use safe APIs. |
| NFR-SEC-04 | Uploads must be validated by extension, declared MIME, and magic bytes; size <= 5 MB. |
| NFR-SEC-05 | RBAC must be enforced by custom middleware; 302 for anonymous, 403 for wrong role. |
| NFR-SEC-06 | Secrets must come from `.env`, excluded from version control. |
| NFR-SEC-07 | All database access must use the ORM / parameterised queries. |
| NFR-SEC-08 | Uploaded files must not be publicly served; downloads are authorization-checked. |
| NFR-SEC-09 | `next` redirects must be validated against allowed hosts. |
| NFR-SEC-10 | Production mode enables secure cookies, HSTS, and SSL redirect. |

### 4.2 Usability and responsiveness

| ID | Requirement |
|----|-------------|
| NFR-UX-01 | Layout must adapt at 1200px+, 768px, and 375px with no horizontal scrollbar. |
| NFR-UX-02 | Navigation collapses into a hamburger menu below `lg`. |
| NFR-UX-03 | Forms show inline error messages and preserve user input. |
| NFR-UX-04 | Actions provide immediate feedback (spinners, toasts, row updates). |
| NFR-UX-05 | Status and risk use accessible badge colours and text labels. |

### 4.3 Performance and reliability

| ID | Requirement |
|----|-------------|
| NFR-PERF-01 | Dashboard aggregations avoid N+1 queries through correlated subqueries/annotations. |
| NFR-PERF-02 | Core list endpoints cap results (200 rows) to bound response size. |
| NFR-PERF-03 | Client-side debouncing prevents request storms while typing. |
| NFR-PERF-04 | Hour computation and review state transitions are atomic per request. |

### 4.4 Maintainability

| ID | Requirement |
|----|-------------|
| NFR-MNT-01 | Strict separation: models (rules), forms (validation), views (controllers), middleware (RBAC). |
| NFR-MNT-02 | Configuration is environment-driven; no secrets in source. |
| NFR-MNT-03 | Automated tests cover models, RBAC, uploads, APIs, CSRF, and XSS. |

---

## 5. External interfaces

### 5.1 User interfaces

- Landing page with role cards and demo credentials.
- Login and student registration.
- Student: dashboard, daily logs, submissions, profile.
- Advisor: dashboard, student tracker, log reviews, submission grading.
- Error pages: 403 and 404.
- Async modals for submission details and log review.

### 5.2 API interfaces

JSON endpoints documented in [`API.md`](API.md). Requests and responses use
`application/json`; writes require CSRF tokens. Errors use standard HTTP codes
(400 validation, 403 authorization, 404 not found, 409 conflict).

### 5.3 File interfaces

- Upload: PDF only, max 5 MB, magic-byte checked.
- Storage: `media/submissions/<student_number>/<year>/<month>/<filename>`.
- Download: streamed by an authorization-checked view with `Content-Type:
  application/pdf` and `X-Content-Type-Options: nosniff`.

### 5.4 Database interface

MySQL/MariaDB through the Django ORM. Schema in 3NF with explicit primary keys,
foreign keys, indexes, unique constraints, and check constraints.

---

## 6. Use cases

### UC-01: Submit a daily log

**Actor:** Student Trainee
**Precondition:** Authenticated student with a placement profile.
**Main flow:**
1. Student opens Daily Logs.
2. Enters work date, clock-in, clock-out, and tasks.
3. Client validates time order, 16-hour cap, date bounds, and task length.
4. Server re-validates through `DailyLogForm` and model `clean()`.
5. Server computes `hours_rendered` and saves the pending log.

**Alternate flow:** Duplicate date -> validation error; clock-out <= clock-in ->
validation error; date outside placement -> validation error.

### UC-02: Review a daily log

**Actor:** Advisor
**Precondition:** A pending log belongs to one of the advisor's advisees.
**Main flow:**
1. Advisor opens the review queue.
2. Reviews the task narrative in a modal.
3. Selects approve or reject; rejection requires remarks.
4. AJAX POST updates status, reviewer, and timestamp without reload.
5. The row updates in place.

### UC-03: Grade a submission

**Actor:** Advisor
**Precondition:** A pending submission belongs to an advisee.
**Main flow:**
1. Advisor opens the grading queue and selects a submission.
2. Modal fetches metadata asynchronously.
3. Advisor approves with a 0-100 score or rejects with feedback.
4. Server validates and persists the decision; the row updates in place.

### UC-04: Filter at-risk students

**Actor:** Advisor
**Main flow:**
1. Advisor opens the student tracker.
2. Types a search term and/or selects a risk level.
3. JavaScript fetches `/advisor/api/students/` with query parameters.
4. The table re-renders without a page reload.

---

## 7. Assumptions and limitations

- A student belongs to exactly one placement and one advisor at a time.
- One daily log is allowed per calendar day per student.
- Hours are computed from a single contiguous clock-in/clock-out pair per day.
- Email delivery, notifications, and biometric integration are out of scope.
- The seeded demo PDFs are synthetic and contain placeholder text.
- The Django development server is used for demonstration; production requires a
  WSGI/ASGI server, HTTPS, and a reverse proxy for static/media handling.

---

## 8. Acceptance test coverage

| Area | Automated coverage |
|------|--------------------|
| Hour computation | `HourCalculationTests` |
| Risk computation | `HourCalculationTests.test_risk_status_high_when_far_behind_target` |
| RBAC redirect/403 | `RBACMiddlewareTests` |
| Upload validation | `UploadValidationTests` |
| Review/grade APIs | `APITests` |
| CSRF enforcement | `SecurityTests.test_post_without_csrf_token_is_rejected` |
| XSS escaping | `SecurityTests.test_tasks_are_html_escaped_on_logs_page` |
| Ownership scoping | `APITests.test_submission_detail_is_scoped_to_owner` |

Run with `python manage.py test -v 2` (22 tests).
