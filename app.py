from flask import Flask, render_template, request, redirect, url_for, session, flash
from functools import wraps
from db import get_db

# =========================
# BLUEPRINT IMPORTS
# =========================
from members import members_bp
from activities import activities_bp
from attendances import attendances_bp
from announcements import announcements_bp
from banks import banks_bp
from bible_studies import bible_studies_bp
from board import board_bp
from groups import groups_bp
from income_expenses import income_bp
from reports import reports_bp
from events import events_bp
from payment_items import payment_items_bp
from bank_transactions import bank_transactions_bp

app = Flask(__name__)
app.secret_key = "your_secret_key_here"  # change in production


# =========================
# RESTRICTION: DISABLE CACHE (BLOCK BACK BUTTON)
# =========================
@app.after_request
def add_no_cache_headers(response):
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response


# =========================
# REGISTER BLUEPRINTS
# =========================
app.register_blueprint(members_bp)
app.register_blueprint(activities_bp, url_prefix="/activities")
app.register_blueprint(attendances_bp, url_prefix="/attendances")
app.register_blueprint(announcements_bp, url_prefix="/announcements")
app.register_blueprint(banks_bp, url_prefix="/banks")
app.register_blueprint(bible_studies_bp, url_prefix="/bible_studies")
app.register_blueprint(board_bp, url_prefix="/board")
app.register_blueprint(groups_bp, url_prefix="/groups")
app.register_blueprint(income_bp, url_prefix="/income_expenses")
app.register_blueprint(reports_bp, url_prefix="/reports")
app.register_blueprint(events_bp, url_prefix="/events")
app.register_blueprint(payment_items_bp, url_prefix="/payment_items")
app.register_blueprint(bank_transactions_bp, url_prefix="/bank_transactions")


# =========================
# LOGIN REQUIRED (STRICT — USER_ID ONLY)
# =========================
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            session.clear()   # kill any stale session
            flash("Please log in first", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function


# =========================
# LOGIN
# =========================
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        test = request.form.get("test")
        testcode = request.form.get("testcode")

        if not test or not testcode:
            flash("All fields are required", "danger")
            return redirect(url_for("login"))

        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM users WHERE test = %s LIMIT 1",
            (test,)
        )
        user = cursor.fetchone()

        if user and user["testcode"] == testcode:
            session.clear()   # prevent session reuse/fixation

            # SAVE SESSION (UNCHANGED)
            session["user_id"] = user["id"]
            session["role"] = user["category"]

            flash("Login successful", "success")
            return redirect(url_for("home"))
        else:
            flash("Invalid Test or Test Code", "danger")

    return render_template("login.html")


# =========================
# HOME / DASHBOARD (LOCKED)
# =========================
@app.route("/")
@login_required
def home():
    return render_template(
        "header.html",
        role=session.get("role"),
        user_id=session.get("id")
    )


# =========================
# LOGOUT (FORCED RE-LOGIN)
# =========================
@app.route("/logout")
@login_required
def logout():
    session.clear()
    flash("You have been logged out", "success")
    return redirect(url_for("login"))


# =========================
# RUN SERVER
# =========================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
