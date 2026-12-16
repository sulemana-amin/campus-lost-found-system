# System Design Document
**Project:** USTED Campus Lost & Found Management System  
**Version:** 1.1 — Final submission

---

## 1. Architecture overview

The system follows a classic three-tier web architecture:

```
┌─────────────────────────────────────────────────────────────┐
│  Presentation tier                                          │
│  Jinja2 HTML templates + CSS (USTED brand) + Lucide icons  │
│  Responsive layout, dark mode, image upload preview        │
└───────────────────────────┬─────────────────────────────────┘
                            │ HTTP requests / rendered HTML
┌───────────────────────────▼─────────────────────────────────┐
│  Application tier  (app.py + email_service.py)              │
│  Flask routes, Flask-Login session management               │
│  Input validation, business rules, role-based access        │
│  Calls Brevo API for transactional email (external service) │
└───────────────────────────┬─────────────────────────────────┘
                            │ SQLAlchemy ORM queries
┌───────────────────────────▼─────────────────────────────────┐
│  Data tier                                                  │
│  SQLite (dev) / PostgreSQL-compatible (production)          │
│  Tables: user, item, claim, notification                    │
└─────────────────────────────────────────────────────────────┘
```

## 2. Technology choices

| Component        | Technology              | Rationale                                               |
|------------------|-------------------------|---------------------------------------------------------|
| Web framework    | Flask 3.x               | Lightweight, Python-native, well-documented for learning |
| ORM              | Flask-SQLAlchemy 3.x    | Declarative models, easy migrations via `db.create_all` |
| Authentication   | Flask-Login             | Session management, `login_required` decorator          |
| Password hashing | Werkzeug PBKDF2         | Industry-standard; built into the Flask stack           |
| Database         | SQLite (development)    | Zero-config, file-based, sufficient for prototype scale |
| External service | Brevo transactional API | Free tier, simple REST SDK, used for email notifications |
| Front-end        | Jinja2 + vanilla CSS    | No build step required; keeps scope manageable          |
| Icons            | Lucide (CDN)            | MIT-licensed, consistent SVG icon family                |
| Testing          | pytest                  | Simple fixture model, integrates with Flask test client |

## 3. Database schema

```
user
  id            INTEGER  PK
  name          TEXT     NOT NULL
  email         TEXT     UNIQUE NOT NULL
  password_hash TEXT     NOT NULL
  role          TEXT     DEFAULT 'student'
  created_at    DATETIME DEFAULT utcnow

item
  id             INTEGER  PK
  user_id        INTEGER  FK → user.id
  title          TEXT     NOT NULL
  description    TEXT     NOT NULL
  category       TEXT     NOT NULL
  location       TEXT     NOT NULL
  item_type      TEXT     NOT NULL  ('lost' | 'found')
  status         TEXT     DEFAULT 'open'  ('open' | 'resolved')
  image_filename TEXT     NULLABLE
  created_at     DATETIME DEFAULT utcnow

claim
  id           INTEGER  PK
  item_id      INTEGER  FK → item.id
  claimant_id  INTEGER  FK → user.id
  message      TEXT     NOT NULL
  claim_status TEXT     DEFAULT 'pending'  ('pending' | 'approved' | 'rejected')
  created_at   DATETIME DEFAULT utcnow

notification
  id         INTEGER  PK
  user_id    INTEGER  FK → user.id
  message    TEXT     NOT NULL
  is_read    BOOLEAN  DEFAULT FALSE
  created_at DATETIME DEFAULT utcnow
```

## 4. Route map

| Method | URL                                   | Auth        | Purpose                                 |
|--------|---------------------------------------|-------------|-----------------------------------------|
| GET    | /                                     | Public      | Home page — recent items + statistics   |
| GET    | /search                               | Public      | Filtered, paginated item search         |
| GET    | /item/<id>                            | Public      | Item detail + claim form                |
| GET/POST | /report                             | Student     | Submit new item report                  |
| GET/POST | /item/<id>/edit                     | Owner/Admin | Edit an item report                     |
| POST   | /item/<id>/delete                     | Owner/Admin | Delete an item report                   |
| POST   | /claim/<id>                           | Student     | Submit a claim                          |
| GET    | /dashboard                            | Student     | Personal reports and claims             |
| GET    | /notifications                        | Student     | View + mark-read notifications          |
| GET/POST | /register                           | Public      | Account registration                    |
| GET/POST | /login                              | Public      | Authentication                          |
| GET    | /logout                               | Student     | Log out                                 |
| GET    | /admin                                | Admin       | Dashboard: stats, claims, items, users  |
| POST   | /admin/claim/<id>/<decision>          | Admin       | Approve or reject a claim               |
| POST   | /admin/item/<id>/delete               | Admin       | Delete any item                         |
| POST   | /admin/user/<id>/toggle-role          | Admin       | Promote/demote user role                |
| POST   | /admin/user/<id>/delete               | Admin       | Delete a user account                   |

## 5. External service integration (Brevo email API)

`email_service.py` wraps the `sib-api-v3-sdk` package. Two public functions are called from `app.py`:

- `send_claim_decision_email(to_email, to_name, item_title, decision)` — called in `review_claim` after the admin decision is committed.
- `send_claim_received_email(to_email, to_name, item_title, claimant_name)` — called in `claim` after the claim is committed.

If `BREVO_API_KEY` is absent (development), both functions print a formatted sandbox log to stdout and return `True` so the application flow continues uninterrupted. This satisfies the brief requirement for an external service while keeping local development credential-free.

## 6. File upload design

- Allowed types: PNG, JPG, JPEG, GIF, WEBP
- Max size: 5 MB (enforced by Flask's `MAX_CONTENT_LENGTH`)
- Storage: `static/uploads/` with filenames prefixed by a Unix timestamp to avoid collisions
- `secure_filename` from Werkzeug is applied to sanitise user-supplied filenames

## 7. Security notes (prototype limitations)

| Issue                     | Current state            | Production fix                              |
|---------------------------|--------------------------|---------------------------------------------|
| CSRF protection           | Not implemented          | Add Flask-WTF                               |
| Secret key                | Env var with dev default | Require env var; fail fast if absent        |
| HTTPS                     | Not enforced             | Use a reverse proxy (nginx) with TLS        |
| Rate limiting             | Not implemented          | Add Flask-Limiter                           |
| Email verification        | Not implemented          | Send confirmation email on register         |
| File upload sanitisation  | Type + size checked      | Add content-based MIME detection (python-magic) |
| Database                  | SQLite                   | PostgreSQL with connection pooling          |
