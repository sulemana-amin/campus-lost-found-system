# Sprint Plans — USTED Campus Lost & Found System

## Role rotation schedule

| Weeks   | Project Manager | Lead Developer | Tester | Documentation Lead |
|---------|----------------|----------------|--------|--------------------|
| 1 – 3   | Member A       | Member B       | Member C | Member D          |
| 4 – 6   | Member B       | Member C       | Member D | Member A          |
| 7 – 8   | Member C       | Member D       | Member A | Member B          |

Record all role changes in meeting minutes. Every member must have meaningful commits and must participate in at least one code review.

---

## Week-by-week plan

### Week 1 — Planning
**Goal:** Agree on the problem, divide responsibilities, set up infrastructure.

| Task | Owner | Done? |
|------|-------|-------|
| Define problem statement and scope | PM | ✅ |
| Create GitHub repository and invite all members | Lead Dev | ✅ |
| Draft initial SRS (sections 1–3) | Docs Lead | ✅ |
| Agree on technology stack (Flask + SQLite + Brevo) | All | ✅ |
| Create project board (GitHub Issues or Trello) | PM | ✅ |

**Deliverable:** Problem statement, initial SRS, GitHub repo with README.

---

### Week 2 — Analysis & Design
**Goal:** Finalise requirements, produce UML diagrams, design the database schema.

| Task | Owner | Done? |
|------|-------|-------|
| Complete SRS functional and non-functional requirements | Docs Lead | ✅ |
| Draw use case diagram | Docs Lead | ✅ |
| Draw class diagram | Lead Dev | ✅ |
| Design database schema (ER diagram) | Lead Dev | ✅ |
| Draw activity and sequence diagrams | Tester | ✅ |
| Identify external service (Brevo email API) | PM | ✅ |

**Deliverable:** `docs/UML.md` with all five diagrams, `docs/Design.md` architecture section.

---

### Week 3 — Foundation
**Goal:** Working Flask app with database and authentication.

| Task | Owner | Done? |
|------|-------|-------|
| Flask app scaffold (app.py, requirements.txt) | Lead Dev | ✅ |
| SQLAlchemy models: User, Item, Claim, Notification | Lead Dev | ✅ |
| Registration and login routes | Lead Dev | ✅ |
| Base Jinja template and CSS skeleton | Lead Dev | ✅ |
| TC01, TC02, TC04, TC05 automated tests | Tester | ✅ |

**Deliverable:** Runnable app with auth, passing initial automated tests.

---

### Week 4 — Reporting
**Goal:** Users can submit and view item reports with photo upload.

| Task | Owner | Done? |
|------|-------|-------|
| Item model `image_filename` field | Lead Dev | ✅ |
| /report route with file upload | Lead Dev | ✅ |
| /item/<id> detail page | Lead Dev | ✅ |
| Dashboard showing own reports | Lead Dev | ✅ |
| Edit and delete own item routes | Lead Dev | ✅ |
| TC06, TC12, TC13 automated tests | Tester | ✅ |

**Deliverable:** Full report creation, editing, deletion with optional photo.

---

### Week 5 — Discovery & Claims
**Goal:** Users can find items and submit claims.

| Task | Owner | Done? |
|------|-------|-------|
| /search route with keyword + category + location filters | Lead Dev | ✅ |
| Pagination (12 per page) | Lead Dev | ✅ |
| /claim/<id> route with duplicate prevention | Lead Dev | ✅ |
| TC07, TC08, TC08b, TC08c automated tests | Tester | ✅ |
| Update SRS with FR-05 through FR-09 | Docs Lead | ✅ |

**Deliverable:** Filtered search and claim submission.

---

### Week 6 — Admin, Notifications & External Service
**Goal:** Admin workflow, in-app notifications, Brevo email integration.

| Task | Owner | Done? |
|------|-------|-------|
| Admin panel: stats, claims review, item table, user table | Lead Dev | ✅ |
| Approve/reject claim routes with item resolution | Lead Dev | ✅ |
| In-app notification creation (claim received, claim decided) | Lead Dev | ✅ |
| Mark-as-read on notification page | Lead Dev | ✅ |
| `email_service.py` with Brevo API + sandbox fallback | Lead Dev | ✅ |
| Wire email calls into claim and review_claim routes | Lead Dev | ✅ |
| TC09, TC09b, TC14 automated tests | Tester | ✅ |
| Update Design.md with external service section | Docs Lead | ✅ |

**Deliverable:** Full admin workflow, notifications, and demonstrated Brevo email (sandbox log).

---

### Week 7 — Verification & Documentation
**Goal:** All tests passing, all documentation complete, bugs fixed.

| Task | Owner | Done? |
|------|-------|-------|
| Run full 19-test suite; all pass | Tester | ✅ |
| Complete test plan with actual results | Tester | ✅ |
| Finalise SRS, Design, UML documents | Docs Lead | ✅ |
| Update Risk Register with any new risks | PM | ✅ |
| Update README with setup and feature list | Docs Lead | ✅ |
| USTED brand colours and logo applied to UI | Lead Dev | ✅ |
| Code review: all members review at least one PR | All | ✅ |

**Deliverable:** All docs final, 19/19 tests pass.

---

### Week 8 — Delivery
**Goal:** Final demo, submission, individual reflections.

| Task | Owner | Done? |
|------|-------|-------|
| Rehearse 10-minute demo (live walkthrough of all features) | PM | ☐ |
| Final check: every member has commits in the repo | PM | ☐ |
| Each member writes individual one-page reflection | All | ☐ |
| Verify GitHub commit history is clean and complete | Lead Dev | ☐ |
| Submit GitHub link, documents, and reflections | PM | ☐ |

**Deliverable:** Final submission package.

---

## Submission checklist

- ☐ GitHub repository with commit history from every member
- ✅ Final SRS (`docs/SRS.md`)
- ✅ UML diagrams (`docs/UML.md`) — 5 diagrams: use case, class, activity ×2, sequence, ER
- ✅ Design document (`docs/Design.md`)
- ✅ Test plan with results — 19 tests, all passed (`docs/Test-Plan.md`)
- ✅ At least one automated test — 19 automated tests in `tests/test_app.py`
- ✅ Risk register (`docs/Risk-Register.md`)
- ✅ Sprint plans (`docs/Sprint-Plans.md`)
- ✅ At least one external service — Brevo transactional email API (`email_service.py`)
- ☐ 10-minute demo and presentation
- ☐ Individual one-page reflections (one per member) — template in `docs/Reflection-Guide.md`
