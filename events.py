from flask import Blueprint, render_template, request, redirect, url_for
from db import get_db
from datetime import date

events_bp = Blueprint("events", __name__)

# =========================
# VIEW EVENTS
# =========================
@events_bp.route("/events")
def events():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM church_events ORDER BY event_date DESC")
    events = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("events.html", events=events)


# =========================
# ADD EVENT
# =========================
@events_bp.route("/add", methods=["POST"])
def add_event():
    db = get_db()
    cursor = db.cursor()

    event_name = request.form.get("event_name")
    description = request.form.get("description")
    event_date = request.form.get("event_date")
    start_time = request.form.get("start_time")
    end_time = request.form.get("end_time")
    location = request.form.get("location")
    organizer = request.form.get("organizer")
    contact_info = request.form.get("contact_info")
    event_type = request.form.get("event_type")
    created_at = date.today()

    cursor.execute("""
        INSERT INTO church_events (
            event_name, description, event_date,
            start_time, end_time, location,
            organizer, contact_info, event_type, created_at
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        event_name, description, event_date,
        start_time, end_time, location,
        organizer, contact_info, event_type, created_at
    ))

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("events.events"))


# =========================
# UPDATE EVENT
# =========================
@events_bp.route("/update", methods=["POST"])
def update_event():
    db = get_db()
    cursor = db.cursor()

    event_id = request.form.get("id")
    event_name = request.form.get("event_name")
    description = request.form.get("description")
    event_date = request.form.get("event_date")
    start_time = request.form.get("start_time")
    end_time = request.form.get("end_time")
    location = request.form.get("location")
    organizer = request.form.get("organizer")
    contact_info = request.form.get("contact_info")
    event_type = request.form.get("event_type")

    cursor.execute("""
        UPDATE church_events SET
            event_name=%s,
            description=%s,
            event_date=%s,
            start_time=%s,
            end_time=%s,
            location=%s,
            organizer=%s,
            contact_info=%s,
            event_type=%s
        WHERE event_id=%s
    """, (
        event_name, description, event_date,
        start_time, end_time, location,
        organizer, contact_info, event_type, event_id
    ))

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("events.events"))


# =========================
# DELETE EVENT
# =========================
@events_bp.route("/delete/<int:event_id>")
def delete_event(event_id):
    db = get_db()
    cursor = db.cursor()

    cursor.execute("DELETE FROM church_events WHERE event_id=%s", (event_id,))
    db.commit()

    cursor.close()
    db.close()

    return redirect(url_for("events.events"))
