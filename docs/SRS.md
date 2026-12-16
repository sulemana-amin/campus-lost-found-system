# Software Requirements Specification (SRS)
**Project:** USTED Campus Lost & Found Management System  
**Institution:** University of Skills Training and Entrepreneurial Development  
**Version:** 1.1 — Final submission  
**Date:** December 2026

---

## 1. Purpose
The USTED Campus Lost & Found Management System provides a centralised web-based platform for students and staff to report, search for, and reclaim lost or found belongings on campus. It replaces ad-hoc notice boards and social media posts with a structured, searchable, and auditable system.

## 2. Scope
The system is a web application accessible from any campus device. It supports:
- Student self-registration and authentication
- Reporting lost and found items with photo upload
- Full-text and filtered search across all open reports
- Claim submission with administrator review and decision workflow
- In-app and email notifications (Brevo external API)
- Admin dashboard with user management and statistics

Out of scope: mobile native apps, payment processing, real-time chat.

## 3. Stakeholders and user classes

| User class    | Description                                                                 |
|---------------|-----------------------------------------------------------------------------|
| Student       | Any registered campus member. Can report, search, and claim items.          |
| Administrator | Designated staff member. Reviews and approves/rejects claims, manages users.|
| Visitor       | Unauthenticated user. Can browse and search open reports only.               |

## 4. Functional requirements

| ID    | Requirement                                                                                               |
|-------|-----------------------------------------------------------------------------------------------------------|
| FR-01 | Users can register with their full name, email address, and a password of at least 8 characters.         |
| FR-02 | Users can log in and log out securely. Passwords are hashed using Werkzeug's PBKDF2 implementation.      |
| FR-03 | Authenticated users can submit a lost or found item report with title, description, category, location, type, and an optional photo (max 5 MB). |
| FR-04 | Authenticated users can edit and delete their own item reports.                                          |
| FR-05 | All users (including visitors) can search open reports by keyword, type, category, and location with paginated results. |
| FR-06 | Authenticated users can view the full detail of any report and submit a claim with an identifying message. |
| FR-07 | The system prevents a user from claiming their own report and prevents duplicate claims.                  |
| FR-08 | Administrators can approve or reject any pending claim.                                                   |
| FR-09 | Approving a claim sets the item status to "resolved" and prevents further claims.                        |
| FR-10 | An in-app notification is created for the claimant when their claim is decided.                          |
| FR-11 | An in-app notification is created for the item reporter when a new claim is submitted.                   |
| FR-12 | The system sends a transactional email via the Brevo API for claim decisions and new claim alerts. Without a live API key, the system logs the email to the console (sandbox mode). |
| FR-13 | Administrators can view all reports and users, delete any report or user, and toggle user roles.         |
| FR-14 | Visiting /notifications marks all unread notifications as read.                                          |
| FR-15 | The site supports a light/dark mode toggle with the preference stored in localStorage.                   |

## 5. Non-functional requirements

| ID     | Requirement                                                                                               |
|--------|-----------------------------------------------------------------------------------------------------------|
| NFR-01 | Passwords are stored as hashes; no plain-text passwords are written to the database.                     |
| NFR-02 | All form inputs are validated server-side before database writes.                                         |
| NFR-03 | The interface is responsive and usable on mobile, tablet, and desktop viewports.                          |
| NFR-04 | The application must return HTTP 200 on the home page within 2 seconds on the development server.        |
| NFR-05 | The codebase is version-controlled in Git with meaningful commit messages from every team member.         |
| NFR-06 | The system uses environment variables for all secrets (SECRET_KEY, BREVO_API_KEY, MAIL_SENDER).          |
| NFR-07 | All automated tests must pass before each submission commit.                                              |

## 6. External service
The brief requires at least one external service. This project integrates the **Brevo (formerly Sendinblue) transactional email API** to send:
1. A claim-decision email to the claimant when an admin approves or rejects their claim.
2. A claim-received email to the item reporter when a new claim is submitted on their report.

The integration is in `email_service.py`. Without a `BREVO_API_KEY` environment variable the module operates in sandbox mode, printing the email content to the console so development works without credentials.

**Setup:**
1. Create a free Brevo account at https://app.brevo.com
2. Generate an API key under SMTP & API → API Keys
3. Set `BREVO_API_KEY=xkeysib-...` and `MAIL_SENDER=noreply@yourdomain.com` in the environment

## 7. System constraints
- The prototype uses Flask 3.x and SQLite. For production, replace SQLite with PostgreSQL and add CSRF protection, rate limiting, and HTTPS.
- File uploads are stored locally in `static/uploads/`; a production deployment should use object storage (e.g. AWS S3).
- The free Brevo tier allows 300 emails/day, which is sufficient for a campus prototype.

## 8. Acceptance criteria
1. A student can register, log in, report an item with or without a photo, search reports, submit a claim, and view a claim decision notification.
2. An administrator can log in, review pending claims, approve or reject them, delete items, and manage users.
3. A claim decision triggers both an in-app notification and an email (or sandbox log).
4. All 19 automated tests pass with `pytest -v`.
5. The application renders correctly on a 375 px mobile viewport.
