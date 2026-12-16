"""
Automated test suite — USTED Campus Lost & Found System
Covers: TC01–TC09 from the Test Plan plus additional edge-case tests.
Run with:  pytest -v
"""

import pytest
from app import app, db, User, Item, Claim, Notification


# ── Fixture ────────────────────────────────────────────────────────────────────

@pytest.fixture()
def client():
    app.config.update(
        TESTING=True,
        SQLALCHEMY_DATABASE_URI="sqlite://",   # in-memory, isolated per test
        WTF_CSRF_ENABLED=False,
    )
    with app.app_context():
        db.drop_all()
        db.create_all()
        # Seed one admin user so admin-route tests have something to work with
        admin = User(name="Admin User", email="admin@usted.edu", role="admin")
        admin.set_password("adminpass1")
        db.session.add(admin)
        db.session.commit()
    with app.test_client() as client:
        yield client
    with app.app_context():
        db.session.remove()
        db.drop_all()


# ── Helpers ────────────────────────────────────────────────────────────────────

def register(client, name="Student One", email="student@usted.edu", password="pass1234"):
    return client.post("/register", data=dict(name=name, email=email, password=password),
                       follow_redirects=True)

def login(client, email="student@usted.edu", password="pass1234"):
    return client.post("/login", data=dict(email=email, password=password),
                       follow_redirects=True)

def login_admin(client):
    return client.post("/login", data=dict(email="admin@usted.edu", password="adminpass1"),
                       follow_redirects=True)

def report_item(client, title="Blue Backpack", item_type="lost",
                category="Bag / Backpack", location="Library"):
    return client.post("/report", data=dict(
        title=title, description="Dark blue North Face backpack with laptop inside.",
        category=category, location=location, item_type=item_type,
    ), follow_redirects=True)


# ── TC01 — Home page loads ──────────────────────────────────────────────────────

def test_home_page_loads(client):
    """TC01: GET / returns 200 and contains expected content."""
    response = client.get("/")
    assert response.status_code == 200
    assert b"Campus Lost" in response.data or b"USTED" in response.data


# ── TC02 — Register valid user ──────────────────────────────────────────────────

def test_register_valid_user(client):
    """TC02: Valid registration creates account and redirects to login."""
    response = register(client)
    assert response.status_code == 200
    assert b"log in" in response.data.lower() or b"Account created" in response.data


# ── TC03 — Duplicate email rejected ────────────────────────────────────────────

def test_duplicate_email_rejected(client):
    """TC03: Registering the same email twice shows an error."""
    register(client)
    response = register(client)   # second attempt, same email
    assert b"already registered" in response.data


# ── TC04 — Valid login ──────────────────────────────────────────────────────────

def test_valid_login(client):
    """TC04: Correct credentials show the dashboard."""
    register(client)
    response = login(client)
    assert response.status_code == 200
    assert b"dashboard" in response.data.lower()


# ── TC05 — Invalid login ────────────────────────────────────────────────────────

def test_invalid_login(client):
    """TC05: Wrong password shows an error message."""
    register(client)
    response = client.post("/login", data=dict(email="student@usted.edu", password="wrongpass"),
                           follow_redirects=True)
    assert b"Invalid email or password" in response.data


# ── TC06 — Report item ──────────────────────────────────────────────────────────

def test_report_item(client):
    """TC06: Authenticated user can report a lost item."""
    register(client)
    login(client)
    response = report_item(client)
    assert response.status_code == 200
    assert b"Blue Backpack" in response.data


# ── TC07 — Search returns matching item ────────────────────────────────────────

def test_search_returns_matching_item(client):
    """TC07: Searching for a keyword returns the matching report."""
    register(client)
    login(client)
    report_item(client, title="Red Umbrella")
    response = client.get("/search?q=Umbrella")
    assert response.status_code == 200
    assert b"Red Umbrella" in response.data


def test_search_returns_no_results_for_unknown(client):
    """TC07b: Searching for a term with no match shows no results."""
    response = client.get("/search?q=xyznotexist")
    assert response.status_code == 200
    assert b"0 results" in response.data or b"No matching" in response.data


# ── TC08 — Submit claim ─────────────────────────────────────────────────────────

def test_submit_claim(client):
    """TC08: A second user can submit a claim on another user's open item."""
    # User A reports an item
    register(client, name="User A", email="a@usted.edu", password="pass1234")
    login(client, email="a@usted.edu")
    report_item(client, title="Silver Laptop")
    client.get("/logout")

    # User B claims it
    register(client, name="User B", email="b@usted.edu", password="pass5678")
    login(client, email="b@usted.edu", password="pass5678")

    with app.app_context():
        item = Item.query.filter_by(title="Silver Laptop").first()
        item_id = item.id

    response = client.post(f"/claim/{item_id}",
                            data=dict(message="This is definitely my laptop, serial XYZ."),
                            follow_redirects=True)
    assert response.status_code == 200
    assert b"submitted" in response.data.lower() or b"dashboard" in response.data.lower()


def test_cannot_claim_own_item(client):
    """TC08b: A user cannot submit a claim on their own report."""
    register(client)
    login(client)
    report_item(client, title="My Own Keys")

    with app.app_context():
        item = Item.query.filter_by(title="My Own Keys").first()
        item_id = item.id

    response = client.post(f"/claim/{item_id}",
                            data=dict(message="This is definitely mine for sure."),
                            follow_redirects=True)
    assert b"cannot submit a claim on your own" in response.data


def test_cannot_duplicate_claim(client):
    """TC08c: A user cannot submit two claims for the same item."""
    register(client, name="User A", email="a@usted.edu")
    login(client, email="a@usted.edu")
    report_item(client, title="Gold Ring")
    client.get("/logout")

    register(client, name="User B", email="b@usted.edu", password="pass5678")
    login(client, email="b@usted.edu", password="pass5678")

    with app.app_context():
        item = Item.query.filter_by(title="Gold Ring").first()
        item_id = item.id

    client.post(f"/claim/{item_id}", data=dict(message="I lost this ring last Tuesday."),
                follow_redirects=True)
    response = client.post(f"/claim/{item_id}",
                            data=dict(message="I lost this ring last Tuesday."),
                            follow_redirects=True)
    assert b"already submitted" in response.data


# ── TC09 — Admin approves claim ────────────────────────────────────────────────

def test_admin_approve_claim(client):
    """TC09: Admin approving a claim resolves the item and creates a notification."""
    # Student reports then another claims
    register(client, name="Reporter", email="reporter@usted.edu")
    login(client, email="reporter@usted.edu")
    report_item(client, title="Black Wallet")
    client.get("/logout")

    register(client, name="Claimant", email="claimant@usted.edu", password="pass5678")
    login(client, email="claimant@usted.edu", password="pass5678")

    with app.app_context():
        item = Item.query.filter_by(title="Black Wallet").first()
        item_id = item.id

    client.post(f"/claim/{item_id}",
                data=dict(message="This wallet has my student ID inside."),
                follow_redirects=True)
    client.get("/logout")

    # Admin approves
    login_admin(client)

    with app.app_context():
        claim = Claim.query.first()
        claim_id = claim.id

    response = client.post(f"/admin/claim/{claim_id}/approved", follow_redirects=True)
    assert response.status_code == 200

    with app.app_context():
        updated_claim = db.session.get(Claim, claim_id)
        assert updated_claim.claim_status == "approved"
        assert updated_claim.item.status == "resolved"
        note = Notification.query.filter_by(user_id=updated_claim.claimant_id).first()
        assert note is not None
        assert "approved" in note.message


def test_admin_reject_claim(client):
    """TC09b: Admin rejecting a claim keeps the item open."""
    register(client, name="Reporter", email="reporter@usted.edu")
    login(client, email="reporter@usted.edu")
    report_item(client, title="Purple Scarf")
    client.get("/logout")

    register(client, name="Claimant", email="claimant@usted.edu", password="pass5678")
    login(client, email="claimant@usted.edu", password="pass5678")

    with app.app_context():
        item = Item.query.filter_by(title="Purple Scarf").first()
        item_id = item.id

    client.post(f"/claim/{item_id}",
                data=dict(message="I dropped this scarf near the library exit."),
                follow_redirects=True)
    client.get("/logout")

    login_admin(client)

    with app.app_context():
        claim = Claim.query.first()
        claim_id = claim.id

    client.post(f"/admin/claim/{claim_id}/rejected", follow_redirects=True)

    with app.app_context():
        updated_claim = db.session.get(Claim, claim_id)
        assert updated_claim.claim_status == "rejected"
        assert updated_claim.item.status == "open"   # item stays open


# ── Access control ──────────────────────────────────────────────────────────────

def test_admin_panel_blocked_for_students(client):
    """Non-admin users are denied access to the admin panel."""
    register(client)
    login(client)
    response = client.get("/admin", follow_redirects=True)
    assert response.status_code == 403


def test_report_requires_login(client):
    """Unauthenticated users are redirected when trying to report."""
    response = client.get("/report", follow_redirects=True)
    assert b"log in" in response.data.lower()


def test_dashboard_requires_login(client):
    """Unauthenticated users are redirected from the dashboard."""
    response = client.get("/dashboard", follow_redirects=True)
    assert b"log in" in response.data.lower()


# ── Edit & delete ───────────────────────────────────────────────────────────────

def test_edit_own_item(client):
    """Owner can edit their own item report."""
    register(client)
    login(client)
    report_item(client, title="Old Title")

    with app.app_context():
        item = Item.query.filter_by(title="Old Title").first()
        item_id = item.id

    response = client.post(f"/item/{item_id}/edit", data=dict(
        title="New Title", description="Updated description here.",
        category="Keys", location="Cafeteria / Canteen", item_type="lost",
    ), follow_redirects=True)
    assert b"New Title" in response.data


def test_delete_own_item(client):
    """Owner can delete their own item report."""
    register(client)
    login(client)
    report_item(client, title="To Be Deleted")

    with app.app_context():
        item = Item.query.filter_by(title="To Be Deleted").first()
        item_id = item.id

    client.post(f"/item/{item_id}/delete", follow_redirects=True)

    with app.app_context():
        assert db.session.get(Item, item_id) is None


# ── Notifications ───────────────────────────────────────────────────────────────

def test_notifications_marked_read_on_visit(client):
    """Visiting /notifications marks all unread notifications as read."""
    register(client)
    login(client)

    with app.app_context():
        user = User.query.filter_by(email="student@usted.edu").first()
        db.session.add(Notification(user_id=user.id, message="Test note", is_read=False))
        db.session.commit()
        user_id = user.id

    client.get("/notifications")

    with app.app_context():
        note = Notification.query.filter_by(user_id=user_id).first()
        assert note.is_read is True
