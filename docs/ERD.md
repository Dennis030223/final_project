# Entity-Relationship Diagram (ERD)

OJT Manager uses four normalized tables. The diagram below is written in Mermaid
and renders on GitHub / GitLab / VS Code (Mermaid extension).

```mermaid
erDiagram
    USER ||--o| STUDENT_PROFILE : "has placement"
    USER ||--o{ STUDENT_PROFILE : "advises"
    STUDENT_PROFILE ||--o{ DAILY_LOG : "files"
    STUDENT_PROFILE ||--o{ SUBMISSION : "uploads"
    USER ||--o{ DAILY_LOG : "reviews"
    USER ||--o{ SUBMISSION : "grades"

    USER {
        bigint id PK
        varchar username UK
        varchar email UK
        varchar password "PBKDF2 hash"
        varchar first_name
        varchar last_name
        varchar role "STUDENT | ADVISOR | ADMIN"
        bool is_active
        bool is_staff
        bool is_superuser
    }

    STUDENT_PROFILE {
        bigint user_id PK, FK "1:1 to USER"
        varchar student_number UK
        varchar program
        varchar company
        varchar industry_mentor
        bigint advisor_id FK "USER(ADVISOR)"
        int required_hours
        date start_date
        date end_date
        datetime created_at
        datetime updated_at
    }

    DAILY_LOG {
        bigint id PK
        bigint student_id FK "STUDENT_PROFILE"
        date work_date
        datetime clock_in
        datetime clock_out
        decimal hours_rendered
        text tasks
        varchar status "PENDING | APPROVED | REJECTED"
        text remarks
        bigint reviewed_by_id FK "USER(ADVISOR)"
        datetime reviewed_at
        datetime created_at
        datetime updated_at
    }

    SUBMISSION {
        bigint id PK
        bigint student_id FK "STUDENT_PROFILE"
        varchar kind "WEEKLY | MILESTONE"
        int week_number "nullable for milestones"
        varchar title
        varchar file
        int file_size
        varchar mime_type
        varchar status "PENDING | APPROVED | REJECTED"
        decimal score "0-100"
        text feedback
        datetime submitted_at
        bigint reviewed_by_id FK "USER(ADVISOR)"
        datetime reviewed_at
    }
```

## Relationship cardinalities

| Relationship | Cardinality | Rule |
|--------------|-------------|------|
| `USER` -> `STUDENT_PROFILE` (placement) | 1 : 0..1 | A student account has at most one placement profile |
| `USER` -> `STUDENT_PROFILE` (advising) | 1 : 0..N | One advisor supervises many students; an advisor cannot be deleted while assigned (`PROTECT`) |
| `STUDENT_PROFILE` -> `DAILY_LOG` | 1 : 0..N | A trainee files many daily logs; cascade delete |
| `STUDENT_PROFILE` -> `SUBMISSION` | 1 : 0..N | A trainee uploads many documents; cascade delete |
| `USER` -> `DAILY_LOG` / `SUBMISSION` (review) | 1 : 0..N | Reviewer link is optional until reviewed; `SET_NULL` preserves history |

## Third Normal Form (3NF) justification

**1NF - atomic values / no repeating groups**

- Logs and submissions are separate child tables; the profile row contains no
  repeating arrays of hours or files.
- Every column stores a single scalar value.

**2NF - no partial dependency on part of a key**

- Every table uses a single-column primary key (`app_user.id`,
  `app_studentprofile.user_id`, `app_dailylog.id`, `app_submission.id`), so
  partial-key dependencies cannot occur. Student number is a separate unique
  attribute, not part of the key.

**3NF - no transitive dependencies**

- `StudentProfile` stores only placement attributes plus the `advisor_id`
  reference. Advisor name/email live once in `USER`.
- Reviewer identity is referenced through `reviewed_by_id`, never copied into
  logs or submissions.
- Derived values are not stored in the schema:
  - `hours_rendered` is computed in `DailyLog.save()` from the authoritative
    clock timestamps.
  - Approved-hour totals, progress percentage, expected hours, and risk status
    are computed by ORM aggregations / model methods.
  - `file_size` and `mime_type` are metadata captured at upload time, dependent
    only on the file key.

## Keys and constraints

**Primary keys**

| Table | Primary key |
|-------|-------------|
| `app_user` | `id` (BigAutoField) |
| `app_studentprofile` | `user_id` (OneToOne / shared PK) |
| `app_dailylog` | `id` |
| `app_submission` | `id` |

**Unique constraints**

- `app_user.username`
- `app_user.email`
- `app_studentprofile.student_number`
- `(student_id, work_date)` on `app_dailylog` - one log per trainee per day
- `(student_id, kind, week_number)` on `app_submission` - duplicate weekly reports
  are blocked; milestones use `week_number = NULL`, which MySQL treats as distinct.

**Foreign keys**

| Child column | References | On delete |
|--------------|------------|-----------|
| `studentprofile.user_id` | `user.id` | CASCADE |
| `studentprofile.advisor_id` | `user.id` | PROTECT |
| `dailylog.student_id` | `studentprofile.user_id` | CASCADE |
| `dailylog.reviewed_by_id` | `user.id` | SET NULL |
| `submission.student_id` | `studentprofile.user_id` | CASCADE |
| `submission.reviewed_by_id` | `user.id` | SET NULL |

**Check constraints**

- `profile_end_after_start`: `end_date > start_date`
- `profile_required_hours_positive`: `required_hours > 0`
- `log_clock_out_after_clock_in`: `clock_out > clock_in`

**Indexes**

| Table | Index | Supports |
|-------|-------|----------|
| `app_studentprofile` | `(advisor_id)` | Advisor's advisee list |
| `app_studentprofile` | `(start_date, end_date)` | Placement period queries |
| `app_dailylog` | `(student_id, status)` | Approved-hour aggregation, per-student filters |
| `app_dailylog` | `(student_id, work_date)` | Daily log lookups / uniqueness |
| `app_dailylog` | `(status)` | Review queues |
| `app_submission` | `(student_id, status)` | Student submission lists |
| `app_submission` | `(kind, status)` | Advisor queues by type |
| `app_submission` | `(status)` | Pending queues |

## Derived values (computed, not stored)

| Value | Location | Formula |
|-------|----------|---------|
| `hours_rendered` | `DailyLog.save()` | `(clock_out - clock_in) / 1 hour`, rounded to 2 dp |
| Approved hours | `StudentProfile.hours_by_status()` | `SUM(hours_rendered) WHERE status = APPROVED` |
| Progress % | `StudentProfile.progress_percent` | `approved / required * 100`, capped at 100 |
| Expected hours | `StudentProfile.expected_hours_to_date()` | Linear target based on elapsed placement days |
| Risk status | `StudentProfile.risk_status()` | Progress ratio vs target, pending-log count, rejected submissions |

## Data dictionary reference

See `backend/app/models.py` for the authoritative field definitions, help text,
validators, and constraint names. The generated MySQL schema is included in
`database_seed.sql`.
