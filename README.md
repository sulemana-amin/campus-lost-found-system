# USTED Campus Lost & Found Management System

**University of Skills Training and Entrepreneurial Development**  
Group software project — Week 8 final submission

---

## What it does

A web application where USTED students and staff can:
- **Report** lost or found items with a photo, category, and location
- **Search** all open reports by keyword, type, category, and location
- **Claim** an item by submitting an identifying message for admin review
- **Receive notifications** (in-app and email) when a claim is decided
- **Administer** the system: review claims, manage users, view statistics

---

## Core features (brief requires 3–5)

| # | Feature | Status |
|---|---------|--------|
| 1 | User registration, login, and role-based access | ✅ |
| 2 | Lost/found item reporting with photo upload | ✅ |
| 3 | Full-text and filtered search with pagination | ✅ |
| 4 | Claim submission and admin approval/rejection workflow | ✅ |
| 5 | Transactional email via Brevo API (external service) | ✅ |

---

## External service — Brevo email API

The brief requires at least one external service. This project uses the **Brevo transactional email API** to send:
- A **claim-received** email to the item reporter when someone files a claim
- A **claim-decision** email to the claimant when an admin approves or rejects their claim

**Setup (one-time):**
1. Create a free account at https://app.brevo.com
2. SMTP & API → API Keys → Generate a key
3. Set environment variables:
   ```powershell
   $env:BREVO_API_KEY = "xkeysib-..."
   $env:MAIL_SENDER   = "noreply@yourdomain.com"
   ```

Without `BREVO_API_KEY` the app runs in **sandbox mode**: email content is printed to the console and no real email is sent. All automated tests use sandbox mode.

---

## Setup

### Requirements
- Python 3.10 or later
- pip

### Install and run

```powershell
# 1. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate          # Windows PowerShell

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the development server
python app.py

# 4. Open in browser
# http://127.0.0.1:5000
```

### Create an administrator account

Register a normal account first, then open a Python shell in the project directory:

```python
from app import app, db, User
with app.app_context():
    u = User.query.filter_by(email="your@email.com").first()
    u.role = "admin"
    db.session.commit()
```

---

## Run automated tests

```powershell
pytest tests/test_app.py -v
```

**Result (Week 8):** 19 tests, 19 passed, 0 failed.

---

## Project documents

| Document | Location |
|----------|----------|
| Software Requirements Specification | `docs/SRS.md` |
| System Design | `docs/Design.md` |
| UML Diagrams (5 diagrams, Mermaid) | `docs/UML.md` |
| Test Plan with results | `docs/Test-Plan.md` |
| Risk Register | `docs/Risk-Register.md` |
| Sprint Plans | `docs/Sprint-Plans.md` |
| Individual Reflection template | `docs/Reflection-Guide.md` |

---

## Important limitations (prototype)

This is an educational prototype. Before any public deployment:
- Add CSRF protection (Flask-WTF)
- Replace SQLite with PostgreSQL
- Enforce HTTPS with a reverse proxy
- Add rate limiting (Flask-Limiter)
- Add email verification on registration
- Use content-based MIME detection for uploaded files
- Never commit `SECRET_KEY` or `BREVO_API_KEY` to source control

---

## Tech stack

- **Backend:** Python 3, Flask 3, Flask-SQLAlchemy, Flask-Login
- **Database:** SQLite (dev) — PostgreSQL-compatible
- **External service:** Brevo transactional email API
- **Frontend:** Jinja2 templates, vanilla CSS (USTED brand), Lucide icons
- **Testing:** pytest
