# Test Plan — USTED Campus Lost & Found System

## 1. Scope
This test plan covers functional testing of all core features and automated regression tests for the USTED Campus Lost & Found System.

## 2. Test environment
- Python 3.14, Flask 3.1, SQLite (in-memory for automated tests)
- pytest 9.2
- Run: `pytest tests/test_app.py -v`

## 3. Manual test results

| ID    | Test case                              | Steps                                                                                     | Expected result                                        | Actual result                                          | Status |
|-------|----------------------------------------|-------------------------------------------------------------------------------------------|--------------------------------------------------------|--------------------------------------------------------|--------|
| TC01  | Home page loads                        | GET /                                                                                     | HTTP 200, page title contains "USTED"                  | HTTP 200, page contains "Campus Lost"                  | ✅ PASS |
| TC02  | Register valid user                    | POST /register with valid name, email, password ≥8 chars                                 | Account created, redirected to login with success msg  | Redirected to /login, flash "Account created"          | ✅ PASS |
| TC03  | Duplicate email rejected               | POST /register with an email already in the database                                      | Flash "already registered", form shown again           | Flash message shown, no duplicate created              | ✅ PASS |
| TC04  | Valid login                            | POST /login with correct credentials                                                      | Redirected to /dashboard                               | Dashboard page loaded                                  | ✅ PASS |
| TC05  | Invalid login                          | POST /login with wrong password                                                           | Flash "Invalid email or password"                      | Flash message shown, login page re-displayed           | ✅ PASS |
| TC06  | Report lost/found item                 | Log in → POST /report with all fields filled                                              | Item saved, redirected to item detail page             | Item detail page loaded with correct data              | ✅ PASS |
| TC07  | Search returns matching item           | GET /search?q=keyword with a known item in the database                                  | Matching item card shown                               | Correct item displayed                                 | ✅ PASS |
| TC07b | Search returns empty for unknown term  | GET /search?q=xyznotexist                                                                 | "0 results" or "No matching" message                   | Empty state displayed                                  | ✅ PASS |
| TC08  | Submit claim                           | Log in as User B → POST /claim/<id> on User A's item                                     | Claim saved, in-app notification sent to reporter      | Claim created, notification row in database            | ✅ PASS |
| TC08b | Cannot claim own item                  | Log in → POST /claim/<id> on own item                                                     | Flash "cannot submit a claim on your own report"       | Flash shown, no claim created                          | ✅ PASS |
| TC08c | Cannot submit duplicate claim          | Same user submits two claims on same item                                                 | Flash "already submitted a claim"                      | Flash shown, second claim not created                  | ✅ PASS |
| TC09  | Admin approves claim                   | Log in as admin → POST /admin/claim/<id>/approved                                         | Claim status = approved, item status = resolved        | Database updated correctly, notification created       | ✅ PASS |
| TC09b | Admin rejects claim                    | Log in as admin → POST /admin/claim/<id>/rejected                                         | Claim status = rejected, item stays open               | Database updated correctly                             | ✅ PASS |
| TC10  | Admin panel blocked for students       | Log in as student → GET /admin                                                            | HTTP 403                                               | 403 error page shown                                   | ✅ PASS |
| TC11  | Report page requires login             | GET /report without authentication                                                        | Redirect to /login                                     | Redirected to login page                               | ✅ PASS |
| TC12  | Edit own item                          | Log in → POST /item/<id>/edit with new data                                               | Item updated, detail page shows new values             | Detail page shows updated title                        | ✅ PASS |
| TC13  | Delete own item                        | Log in → POST /item/<id>/delete                                                           | Item removed from database                             | Item no longer exists in database                      | ✅ PASS |
| TC14  | Notifications marked read on visit     | Create unread notification → GET /notifications                                           | is_read set to True                                    | Database confirmed is_read = True                      | ✅ PASS |
| TC15  | Email sandbox (external service)       | Trigger claim decision without BREVO_API_KEY set                                          | Console log printed, no crash                          | Sandbox log printed to stdout                          | ✅ PASS |

## 4. Automated test results

Run on: 2026-12-14 | Python 3.14 | pytest 9.2

```
tests/test_app.py::test_home_page_loads                        PASSED
tests/test_app.py::test_register_valid_user                    PASSED
tests/test_app.py::test_duplicate_email_rejected               PASSED
tests/test_app.py::test_valid_login                            PASSED
tests/test_app.py::test_invalid_login                          PASSED
tests/test_app.py::test_report_item                            PASSED
tests/test_app.py::test_search_returns_matching_item           PASSED
tests/test_app.py::test_search_returns_no_results_for_unknown  PASSED
tests/test_app.py::test_submit_claim                           PASSED
tests/test_app.py::test_cannot_claim_own_item                  PASSED
tests/test_app.py::test_cannot_duplicate_claim                 PASSED
tests/test_app.py::test_admin_approve_claim                    PASSED
tests/test_app.py::test_admin_reject_claim                     PASSED
tests/test_app.py::test_admin_panel_blocked_for_students       PASSED
tests/test_app.py::test_report_requires_login                  PASSED
tests/test_app.py::test_dashboard_requires_login               PASSED
tests/test_app.py::test_edit_own_item                          PASSED
tests/test_app.py::test_delete_own_item                        PASSED
tests/test_app.py::test_notifications_marked_read_on_visit     PASSED

19 passed in 13.96s
```

## 5. Known limitations
- No CSRF protection in the prototype (Flask-WTF not added to keep the scope to the brief).
- File upload tests require a real multipart request; image upload is verified manually.
- Brevo live email sending requires a valid API key set in the environment variable `BREVO_API_KEY`; sandbox mode is used in automated tests.
