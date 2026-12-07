# API Specification

Base URL: `http://127.0.0.1:8000`

All JSON APIs:
- accept and return `application/json` (unless noted);
- require an authenticated session;
- enforce role access through custom RBAC middleware;
- require a valid CSRF token on `POST`/`PUT`/`PATCH`/`DELETE`.

---

## Authentication and CSRF

1. Sign in via `POST /login/` (form-encoded) or use the seeded demo accounts.
2. Read the `csrftoken` cookie (Django sets it when a page renders `{% csrf_token %}`).
3. Send the token in the `X-CSRFToken` header for every write request.

```javascript
// static/js/main.js (excerpt)
const token = document.cookie.match(/csrftoken=([^;]+)/)[1];
fetch(url, {
  method: "POST",
  credentials: "same-origin",
  headers: {
    "Content-Type": "application/json",
    "X-CSRFToken": token,
    "Accept": "application/json",
    "X-Requested-With": "XMLHttpRequest"
  },
  body: JSON.stringify(payload)
});
```

| Status | Meaning |
|--------|---------|
| 200 | Success |
| 400 | Validation error (JSON `errors` map included) |
| 403 | Wrong role, CSRF failure, or ownership violation |
| 404 | Resource not found or not visible to this user |
| 409 | Conflict (already reviewed, or cannot delete a reviewed record) |

**Error envelope**

```json
{
  "ok": false,
  "error": "Invalid review payload.",
  "errors": {
    "remarks": [{"code": "required", "message": "This field is required."}]
  }
}
```

Unauthenticated requests to protected namespaces receive a `302` redirect to
`/login/?next=...` (as required by the RBAC middleware).

---

## Student endpoints

### `GET /student/api/dashboard/`

Returns the student's aggregated progress, weekly series, and risk status.

**Response 200**

```json
{
  "ok": true,
  "student": {
    "student_number": "2022-00123",
    "name": "Joshua Cantorna",
    "company": "Northwind Digital Solutions",
    "advisor": "Maria Santos"
  },
  "progress": {
    "required": 486,
    "approved": 204.0,
    "pending": 17.0,
    "rejected": 0.0,
    "remaining": 282.0,
    "expected": 189.0,
    "percent": 41.98
  },
  "log_counts": {"pending": 2, "approved": 24, "rejected": 0},
  "weekly": {
    "labels": ["Oct 20", "Oct 27", "Nov 03", "Nov 10", "Nov 17", "Nov 24", "Dec 01", "Dec 08"],
    "approved": [40.0, 42.5, 40.0, 38.5, 43.0, 0.0, 0.0, 0.0],
    "pending": [0.0, 0.0, 0.0, 0.0, 0.0, 17.0, 0.0, 0.0]
  },
  "risk": "low"
}
```

### `GET /student/api/logs/`

Query parameters (both optional):

| Parameter | Values | Description |
|-----------|--------|-------------|
| `status` | `PENDING`, `APPROVED`, `REJECTED` | Filter by review status |
| `q` | text | Case-insensitive search over tasks and remarks |

**Response 200**

```json
{
  "ok": true,
  "logs": [
    {
      "id": 42,
      "work_date": "2026-12-08",
      "clock_in": "2026-12-08 08:00",
      "clock_out": "2026-12-08 16:30",
      "hours": 8.5,
      "status": "PENDING",
      "status_label": "Pending",
      "tasks": "Implemented responsive dashboard components.",
      "remarks": "",
      "reviewed_by": null,
      "reviewed_at": null,
      "can_delete": true
    }
  ]
}
```

### `DELETE /student/api/logs/<id>/delete/`

Deletes a **pending** log owned by the authenticated student.

| Status | Condition |
|--------|-----------|
| 200 | Deleted; returns `{"ok": true, "deleted": 42}` |
| 403 | Not the owner / wrong role |
| 409 | Already approved or rejected |

### `DELETE /student/api/submissions/<id>/delete/`

Deletes a **pending** submission and its stored file.

| Status | Condition |
|--------|-----------|
| 200 | Deleted; returns `{"ok": true, "deleted": 7}` |
| 403 | Not the owner / wrong role |
| 409 | Already reviewed |

### Document upload (form, not JSON)

`POST /student/submissions/` with `multipart/form-data`:
`kind`, `week_number` (weekly only), `title`, `file`.

Validation (server-authoritative):

- extension must be `.pdf`;
- declared MIME must be `application/pdf`, `application/x-pdf`, or `application/octet-stream`;
- first 1024 bytes must contain the `%PDF-` signature;
- file must be non-empty and `<= 5 MB`;
- weekly reports require `week_number` (1-52) and must be unique per student.

---

## Advisor endpoints

### `GET /advisor/api/dashboard/`

**Response 200**

```json
{
  "ok": true,
  "students": {
    "labels": ["2022-00123", "2022-00124"],
    "approved": [204.0, 153.0],
    "pending": [17.0, 17.0],
    "required": 486
  },
  "risk": {"low": 1, "medium": 1, "high": 0},
  "totals": {"advisees": 2, "pending_logs": 4, "pending_submissions": 6}
}
```

### `GET /advisor/api/students/`

Query parameters:

| Parameter | Values | Description |
|-----------|--------|-------------|
| `q` | text | Matches student number, name, username, company, or program |
| `risk` | `low`, `medium`, `high` | Filter by computed risk |
| `program` | text (exact) | Filter by program |

**Response 200**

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

### `POST /advisor/api/logs/<id>/review/`

Reviews a **pending** log belonging to one of the advisor's advisees.

**Request**

```json
{"action": "approve", "remarks": "Verified against mentor endorsement."}
```

| Field | Rules |
|-------|-------|
| `action` | Required; `approve` or `reject` |
| `remarks` | Optional on approve; required on reject (max 1000 chars) |

**Response 200**

```json
{
  "ok": true,
  "log": {
    "id": 42,
    "work_date": "2026-12-08",
    "clock_in": "2026-12-08 08:00",
    "clock_out": "2026-12-08 16:30",
    "hours": 8.5,
    "status": "APPROVED",
    "status_label": "Approved",
    "tasks": "Implemented responsive dashboard components.",
    "remarks": "Verified against mentor endorsement.",
    "reviewed_by": "Maria Santos",
    "reviewed_at": "2026-12-08 18:20",
    "can_delete": false
  }
}
```

| Status | Condition |
|--------|-----------|
| 400 | Invalid action, missing rejection remarks |
| 403 | Wrong role |
| 404 | Log not found among the advisor's advisees |
| 409 | Log already reviewed |

### `POST /advisor/api/submissions/<id>/grade/`

Grades a **pending** submission belonging to an advisee.

**Request**

```json
{"action": "approve", "score": 92.5, "feedback": "Excellent documentation."}
```

| Field | Rules |
|-------|-------|
| `action` | Required; `approve` or `reject` |
| `score` | Required on approve; range 0-100, up to 2 decimals |
| `feedback` | Optional on approve; required on reject (max 2000 chars) |

**Response 200**

```json
{
  "ok": true,
  "submission": {
    "id": 7,
    "kind": "WEEKLY",
    "kind_label": "Weekly PDF Report",
    "week_number": 3,
    "title": "Weekly progress report - sprint 3",
    "status": "APPROVED",
    "status_label": "Approved",
    "score": 92.5,
    "feedback": "Excellent documentation.",
    "file_size": 812,
    "file_size_display": "812 B",
    "submitted_at": "2026-12-01 09:15",
    "reviewed_by": "Maria Santos",
    "reviewed_at": "2026-12-08 18:22",
    "download_url": "/submissions/7/download/",
    "can_review": false,
    "can_delete": false,
    "student_number": "2022-00123",
    "student_name": "Joshua Cantorna"
  }
}
```

| Status | Condition |
|--------|-----------|
| 400 | Missing score on approve, missing feedback on reject |
| 403 | Wrong role |
| 404 | Submission not found among the advisor's advisees |
| 409 | Already reviewed |

---

## Shared submission endpoints

Accessible to the owning student, the student's assigned advisor, and admins.

### `GET /submissions/<id>/detail/`

Returns the same submission object shown above, without file bytes.

### `GET /submissions/<id>/download/`

Streams the stored PDF.

- `Content-Type: application/pdf`
- `Content-Disposition: inline; filename="OJT-<student>-<title>.pdf"`
- `X-Content-Type-Options: nosniff`
- `Content-Security-Policy: default-src 'none'; object-src 'none'`

| Status | Condition |
|--------|-----------|
| 200 | Authorized download |
| 302 | Not authenticated |
| 403 | Not the owner, their advisor, or an admin |
| 404 | Submission or stored file missing |

---

## Role matrix

| Endpoint | Student | Advisor | Admin |
|----------|---------|---------|-------|
| `/student/api/...` | yes (own data) | 403 | yes |
| `/advisor/api/...` | 403 | yes (own advisees) | yes |
| `/submissions/<id>/detail/` | owner only | assigned advisee | yes |
| `/submissions/<id>/download/` | owner only | assigned advisee | yes |
| `/health/` | public | public | public |

> Administrators are Django superusers or users with `role = ADMIN`.
