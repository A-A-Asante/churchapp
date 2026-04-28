from flask import Blueprint, render_template, request, redirect, url_for
from db import get_db

announcements_bp = Blueprint("announcements", __name__)

# =========================
# VIEW announcements
# =========================
@announcements_bp.route("/announcements")
def announcements():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM announcements ORDER BY announcement_id DESC")
    announcements = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("announcements.html", announcements=announcements)

# =========================
# ADD announcements
# =========================
@announcements_bp.route("/add", methods=["POST"])
def add_announcements():
    db = get_db()
    cursor = db.cursor()

    title = request.form.get("title")
    message = request.form.get("message")
    audience = request.form.get("audience")
    announcement_date = request.form.get("announcement_date")

    cursor.execute("""
        INSERT INTO announcements (title, message, audience, announcement_date)
        VALUES (%s, %s, %s, %s)
    """, (title, message, audience, announcement_date))

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("announcements.announcements"))

# =========================
# UPDATE announcements
# =========================
@announcements_bp.route("/update", methods=["POST"])
def update_announcements():
    db = get_db()
    cursor = db.cursor()

    announcement_id = request.form.get("announcement_id")
    title = request.form.get("title")
    message = request.form.get("message")
    audience = request.form.get("audience")
    announcement_date = request.form.get("announcement_date")

    cursor.execute("""
        UPDATE announcements SET
            title=%s,
            message=%s,
            audience=%s,
            announcement_date=%s
        WHERE announcement_id=%s
    """, (title, message, audience, announcement_date, announcement_id))

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("announcements.announcements"))

# =========================
# DELETE announcements
# =========================
@announcements_bp.route("/delete/<int:announcement_id>")
def delete_announcements(announcement_id):
    db = get_db()
    cursor = db.cursor()

    cursor.execute(
        "DELETE FROM announcements WHERE announcement_id=%s",
        (announcement_id,)
    )
    db.commit()

    cursor.close()
    db.close()

    return redirect(url_for("announcements.announcements"))
