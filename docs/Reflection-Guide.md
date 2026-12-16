# Individual Reflection — USTED Campus Lost & Found System

**Instructions:** Each team member writes their own one-page reflection below. Do not copy another member's text. Describe your actual work, your own experience, and your own learning. Vague or identical reflections will not be credited.

The reflection must:
- State your assigned role(s) and what you personally built or wrote
- Reference **at least two course units** and explain exactly how you applied each one
- Describe one technical or teamwork challenge and how you resolved it
- Include a link to at least one of your commits, a test, a diagram, or a document you authored

---

## Member 1 — [Full Name] | Role: [e.g. Lead Developer / Project Manager]

**Contributions:**
Describe in 2–3 sentences what you personally built. For example: "I implemented the Flask routes for item reporting and the Brevo email integration. I also wrote TC06, TC08, and TC09 in the test plan and ran them manually."

**Unit 1 — [Unit name, e.g. "Database Design"]:**
Explain in 2–3 sentences how you applied this unit. For example: "In the Database Design unit we studied normalisation. I applied this when designing the four tables — User, Item, Claim, Notification — ensuring foreign keys enforced referential integrity and that no data was duplicated across tables."

**Unit 2 — [Unit name, e.g. "Software Testing"]:**
Explain in 2–3 sentences. For example: "The Software Testing unit introduced equivalence partitioning. I applied this to TC03 (duplicate email) and TC08b (self-claim), designing tests that cover the boundary between accepted and rejected inputs rather than only the happy path."

**Challenge:**
Describe one specific technical or teamwork problem. For example: "The Brevo API key was stored in source code during early development, which is a security risk. I refactored `email_service.py` to read from an environment variable and added a sandbox fallback so the app still runs in CI without credentials."

**Evidence:**
- Commit: [paste GitHub commit URL]
- Test written: `test_submit_claim` in `tests/test_app.py`

---

## Member 2 — [Full Name] | Role: [e.g. Tester / Documentation Lead]

**Contributions:**
[Write your own here]

**Unit 1 — [Unit name]:**
[Your application]

**Unit 2 — [Unit name]:**
[Your application]

**Challenge:**
[Your challenge]

**Evidence:**
- Commit: [URL]
- Document authored: `docs/SRS.md`

---

## Member 3 — [Full Name] | Role: [e.g. Project Manager / Lead Developer]

**Contributions:**
[Write your own here]

**Unit 1 — [Unit name]:**
[Your application]

**Unit 2 — [Unit name]:**
[Your application]

**Challenge:**
[Your challenge]

**Evidence:**
- Commit: [URL]
- Sprint plan: `docs/Sprint-Plans.md`

---

## Member 4 — [Full Name] | Role: [e.g. Documentation Lead / Tester]

**Contributions:**
[Write your own here]

**Unit 1 — [Unit name]:**
[Your application]

**Unit 2 — [Unit name]:**
[Your application]

**Challenge:**
[Your challenge]

**Evidence:**
- Commit: [URL]
- UML diagrams: `docs/UML.md`

---

## Member 5 — [Full Name] | Role: [if 5-person team]

**Contributions:**
[Write your own here]

**Unit 1 — [Unit name]:**
[Your application]

**Unit 2 — [Unit name]:**
[Your application]

**Challenge:**
[Your challenge]

**Evidence:**
- Commit: [URL]
