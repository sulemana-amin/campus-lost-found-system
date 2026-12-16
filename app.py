import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, abort
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from email_service import send_claim_decision_email, send_claim_received_email

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-development-key")
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///lost_found.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "static", "uploads")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"


# ── Models ─────────────────────────────────────────────────────────────────────

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default="student", nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(60), nullable=False)
    location = db.Column(db.String(120), nullable=False)
    item_type = db.Column(db.String(10), nullable=False)   # lost | found
    status = db.Column(db.String(20), default="open", nullable=False)
    image_filename = db.Column(db.String(200), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    reporter = db.relationship("User", backref="items")


class Claim(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey("item.id"), nullable=False)
    claimant_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    message = db.Column(db.Text, nullable=False)
    claim_status = db.Column(db.String(20), default="pending", nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    item = db.relationship("Item", backref="claims")
    claimant = db.relationship("User", backref="claims")


class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    message = db.Column(db.String(255), nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    recipient = db.relationship("User", backref="notifications")


# ── Helpers ────────────────────────────────────────────────────────────────────

CATEGORIES = [
    "Phone", "Laptop / Tablet", "ID Card / Student Card",
    "Keys", "Wallet / Purse", "Bag / Backpack",
    "Clothing / Accessories", "Glasses / Sunglasses",
    "Stationery / Books", "Headphones / Earbuds",
    "Sports Equipment", "Jewellery / Watch", "Other",
]

LOCATIONS = [
    "Library", "Main Hall", "Cafeteria / Canteen",
    "Lecture Hall A", "Lecture Hall B", "Lecture Hall C",
    "Science Block", "Engineering Block", "Arts Block",
    "Student Union", "Sports Centre / Gym",
    "Car Park", "Bus Stop / Campus Entrance", "Dormitory",
    "Administration Building", "Other",
]


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def admin_required():
    if not current_user.is_authenticated or current_user.role != "admin":
        abort(403)


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def save_upload(file):
    """Save an uploaded file and return the stored filename, or None."""
    if file and file.filename and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Prefix with timestamp to avoid collisions
        unique_name = f"{int(datetime.utcnow().timestamp())}_{filename}"
        file.save(os.path.join(app.config["UPLOAD_FOLDER"], unique_name))
        return unique_name
    return None


# Inject unread notification count into every template
@app.context_processor
def inject_unread_count():
    if current_user.is_authenticated:
        count = Notification.query.filter_by(user_id=current_user.id, is_read=False).count()
        return {"unread_notifications": count}
    return {"unread_notifications": 0}


# ── Routes ─────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    items = Item.query.filter_by(status="open").order_by(Item.created_at.desc()).limit(8).all()
    stats = {
        "total": Item.query.count(),
        "open": Item.query.filter_by(status="open").count(),
        "resolved": Item.query.filter_by(status="resolved").count(),
    }
    return render_template("index.html", items=items, stats=stats)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 8:
            flash("Enter your name and email, and use a password of at least 8 characters.", "error")
            return render_template("register.html")
        if User.query.filter_by(email=email).first():
            flash("That email is already registered.", "error")
            return render_template("register.html")
        user = User(name=name, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash("Account created — you can now log in.", "success")
        return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)
            next_page = request.args.get("next")
            return redirect(next_page or url_for("dashboard"))
        flash("Invalid email or password.", "error")
    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("index"))


@app.route("/dashboard")
@login_required
def dashboard():
    my_items = Item.query.filter_by(user_id=current_user.id).order_by(Item.created_at.desc()).all()
    my_claims = Claim.query.filter_by(claimant_id=current_user.id).order_by(Claim.created_at.desc()).all()
    return render_template("dashboard.html", my_items=my_items, my_claims=my_claims)


@app.route("/report", methods=["GET", "POST"])
@login_required
def report():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        category = request.form.get("category", "").strip()
        location = request.form.get("location", "").strip()
        item_type = request.form.get("item_type", "")
        if not all([title, description, category, location]) or item_type not in ("lost", "found"):
            flash("Please fill in all fields and select lost or found.", "error")
            return render_template("report.html", categories=CATEGORIES, locations=LOCATIONS)
        image_filename = save_upload(request.files.get("image"))
        item = Item(
            user_id=current_user.id,
            title=title,
            description=description,
            category=category,
            location=location,
            item_type=item_type,
            image_filename=image_filename,
        )
        db.session.add(item)
        db.session.commit()
        flash("Your item report has been submitted.", "success")
        return redirect(url_for("item_detail", item_id=item.id))
    return render_template("report.html", categories=CATEGORIES, locations=LOCATIONS)


@app.route("/item/<int:item_id>")
def item_detail(item_id):
    item = db.session.get(Item, item_id)
    if not item:
        abort(404)
    # Check if current user already has a pending claim on this item
    existing_claim = None
    if current_user.is_authenticated:
        existing_claim = Claim.query.filter_by(item_id=item.id, claimant_id=current_user.id).first()
    return render_template("item_detail.html", item=item, existing_claim=existing_claim)


@app.route("/item/<int:item_id>/edit", methods=["GET", "POST"])
@login_required
def edit_item(item_id):
    item = db.session.get(Item, item_id)
    if not item:
        abort(404)
    if item.user_id != current_user.id and current_user.role != "admin":
        abort(403)
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        category = request.form.get("category", "").strip()
        location = request.form.get("location", "").strip()
        item_type = request.form.get("item_type", "")
        if not all([title, description, category, location]) or item_type not in ("lost", "found"):
            flash("Please fill in all fields.", "error")
            return render_template("edit_item.html", item=item, categories=CATEGORIES, locations=LOCATIONS)
        item.title = title
        item.description = description
        item.category = category
        item.location = location
        item.item_type = item_type
        new_image = save_upload(request.files.get("image"))
        if new_image:
            # Remove old image file if it exists
            if item.image_filename:
                old_path = os.path.join(app.config["UPLOAD_FOLDER"], item.image_filename)
                if os.path.exists(old_path):
                    os.remove(old_path)
            item.image_filename = new_image
        db.session.commit()
        flash("Report updated.", "success")
        return redirect(url_for("item_detail", item_id=item.id))
    return render_template("edit_item.html", item=item, categories=CATEGORIES, locations=LOCATIONS)


@app.route("/item/<int:item_id>/delete", methods=["POST"])
@login_required
def delete_item(item_id):
    item = db.session.get(Item, item_id)
    if not item:
        abort(404)
    if item.user_id != current_user.id and current_user.role != "admin":
        abort(403)
    # Remove uploaded image
    if item.image_filename:
        img_path = os.path.join(app.config["UPLOAD_FOLDER"], item.image_filename)
        if os.path.exists(img_path):
            os.remove(img_path)
    # Cascade-delete claims
    Claim.query.filter_by(item_id=item.id).delete()
    db.session.delete(item)
    db.session.commit()
    flash("Report deleted.", "success")
    return redirect(url_for("dashboard"))


@app.route("/search")
def search():
    q = request.args.get("q", "").strip()
    item_type = request.args.get("type", "")
    category_filter = request.args.get("category", "")
    location_filter = request.args.get("location", "")
    page = request.args.get("page", 1, type=int)
    per_page = 12

    query = Item.query.filter_by(status="open")
    if q:
        like = f"%{q}%"
        query = query.filter(db.or_(
            Item.title.ilike(like),
            Item.description.ilike(like),
            Item.category.ilike(like),
            Item.location.ilike(like),
        ))
    if item_type in ("lost", "found"):
        query = query.filter_by(item_type=item_type)
    if category_filter:
        query = query.filter(Item.category.ilike(f"%{category_filter}%"))
    if location_filter:
        query = query.filter(Item.location.ilike(f"%{location_filter}%"))

    pagination = query.order_by(Item.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
    return render_template(
        "search.html",
        items=pagination.items,
        pagination=pagination,
        q=q,
        item_type=item_type,
        category_filter=category_filter,
        location_filter=location_filter,
        categories=CATEGORIES,
        locations=LOCATIONS,
    )


@app.route("/claim/<int:item_id>", methods=["POST"])
@login_required
def claim(item_id):
    item = db.session.get(Item, item_id)
    if not item or item.status != "open":
        abort(404)
    if item.user_id == current_user.id:
        flash("You cannot submit a claim on your own report.", "error")
        return redirect(url_for("item_detail", item_id=item_id))
    # Prevent duplicate claims
    existing = Claim.query.filter_by(item_id=item.id, claimant_id=current_user.id).first()
    if existing:
        flash("You have already submitted a claim for this item.", "error")
        return redirect(url_for("item_detail", item_id=item_id))
    message = request.form.get("message", "").strip()
    if len(message) < 10:
        flash("Please provide at least 10 characters in your claim message.", "error")
        return redirect(url_for("item_detail", item_id=item_id))
    claim_record = Claim(item_id=item.id, claimant_id=current_user.id, message=message)
    db.session.add(claim_record)
    # Notify the item reporter (in-app + email)
    db.session.add(Notification(
        user_id=item.user_id,
        message=f"{current_user.name} submitted a claim on your report '{item.title}'.",
    ))
    db.session.commit()
    # External email to item reporter
    send_claim_received_email(
        to_email=item.reporter.email,
        to_name=item.reporter.name,
        item_title=item.title,
        claimant_name=current_user.name,
    )
    flash("Your claim has been submitted for review.", "success")
    return redirect(url_for("dashboard"))


@app.route("/notifications")
@login_required
def notifications():
    notes = Notification.query.filter_by(user_id=current_user.id).order_by(Notification.created_at.desc()).all()
    # Mark all as read
    for n in notes:
        n.is_read = True
    db.session.commit()
    return render_template("notifications.html", notes=notes)


@app.route("/notifications/mark-read/<int:note_id>", methods=["POST"])
@login_required
def mark_notification_read(note_id):
    note = db.session.get(Notification, note_id)
    if note and note.user_id == current_user.id:
        note.is_read = True
        db.session.commit()
    return redirect(url_for("notifications"))


# ── Admin ───────────────────────────────────────────────────────────────────────

@app.route("/admin")
@login_required
def admin():
    admin_required()
    claims = Claim.query.order_by(Claim.created_at.desc()).all()
    items = Item.query.order_by(Item.created_at.desc()).all()
    users = User.query.order_by(User.created_at.desc()).all()
    stats = {
        "users": User.query.count(),
        "items": Item.query.count(),
        "open": Item.query.filter_by(status="open").count(),
        "resolved": Item.query.filter_by(status="resolved").count(),
        "claims": Claim.query.count(),
        "pending_claims": Claim.query.filter_by(claim_status="pending").count(),
    }
    return render_template("admin.html", claims=claims, items=items, users=users, stats=stats)


@app.route("/admin/claim/<int:claim_id>/<decision>", methods=["POST"])
@login_required
def review_claim(claim_id, decision):
    admin_required()
    if decision not in ("approved", "rejected"):
        abort(400)
    claim_record = db.session.get(Claim, claim_id)
    if not claim_record:
        abort(404)
    claim_record.claim_status = decision
    if decision == "approved":
        claim_record.item.status = "resolved"
    note = f"Your claim for '{claim_record.item.title}' was {decision}."
    db.session.add(Notification(user_id=claim_record.claimant_id, message=note))
    db.session.commit()
    # External email to claimant
    send_claim_decision_email(
        to_email=claim_record.claimant.email,
        to_name=claim_record.claimant.name,
        item_title=claim_record.item.title,
        decision=decision,
    )
    flash(f"Claim {decision}. Notification sent to claimant.", "success")
    return redirect(url_for("admin"))


@app.route("/admin/item/<int:item_id>/delete", methods=["POST"])
@login_required
def admin_delete_item(item_id):
    admin_required()
    item = db.session.get(Item, item_id)
    if not item:
        abort(404)
    if item.image_filename:
        img_path = os.path.join(app.config["UPLOAD_FOLDER"], item.image_filename)
        if os.path.exists(img_path):
            os.remove(img_path)
    Claim.query.filter_by(item_id=item.id).delete()
    db.session.delete(item)
    db.session.commit()
    flash("Item deleted.", "success")
    return redirect(url_for("admin"))


@app.route("/admin/user/<int:user_id>/toggle-role", methods=["POST"])
@login_required
def toggle_user_role(user_id):
    admin_required()
    user = db.session.get(User, user_id)
    if not user:
        abort(404)
    if user.id == current_user.id:
        flash("You cannot change your own role.", "error")
        return redirect(url_for("admin"))
    user.role = "student" if user.role == "admin" else "admin"
    db.session.commit()
    flash(f"{user.name} is now a {user.role}.", "success")
    return redirect(url_for("admin"))


@app.route("/admin/user/<int:user_id>/delete", methods=["POST"])
@login_required
def admin_delete_user(user_id):
    admin_required()
    user = db.session.get(User, user_id)
    if not user:
        abort(404)
    if user.id == current_user.id:
        flash("You cannot delete your own account.", "error")
        return redirect(url_for("admin"))
    # Clean up items and their images
    for item in user.items:
        if item.image_filename:
            img_path = os.path.join(app.config["UPLOAD_FOLDER"], item.image_filename)
            if os.path.exists(img_path):
                os.remove(img_path)
        Claim.query.filter_by(item_id=item.id).delete()
    Item.query.filter_by(user_id=user.id).delete()
    Claim.query.filter_by(claimant_id=user.id).delete()
    Notification.query.filter_by(user_id=user.id).delete()
    db.session.delete(user)
    db.session.commit()
    flash("User account deleted.", "success")
    return redirect(url_for("admin"))


# ── Error handlers ──────────────────────────────────────────────────────────────

@app.errorhandler(403)
def forbidden(_):
    return render_template("errors/403.html"), 403


@app.errorhandler(404)
def not_found(_):
    return render_template("errors/404.html"), 404


@app.errorhandler(413)
def file_too_large(_):
    flash("Image file is too large. Maximum size is 5 MB.", "error")
    return redirect(request.referrer or url_for("index"))


with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)
