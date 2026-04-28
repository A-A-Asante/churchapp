from flask import Blueprint, render_template, request, redirect, url_for
from db import get_db

activities_bp = Blueprint("activities", __name__)

# =========================
# VIEW aCTIVITIES
# =========================
@activities_bp.route("/activities")
def activities():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM church_activities")
    activities = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("activities.html", activities=activities)

# =========================
# ADD ACTIVITIES
# =========================
@activities_bp.route("/add", methods=["POST"])
def add_activities():
    db = get_db()
    cursor = db.cursor()

    # Get all form data
    activity_name = request.form.get("activity_name")
    description = request.form.get("description")
    activity_day = request.form.get("activity_day")
    start_time = request.form.get("start_time")
    end_time = request.form.get("end_time")
    location = request.form.get("location")
    organizer = request.form.get("organizer")
    contact_info = request.form.get("contact_info")
    activity_type = request.form.get("activity_type")
    

    # Insert into database
    cursor.execute("""
        INSERT INTO church_activities (
            activity_name, description, activity_day, start_time, end_time, location, 
            organizer, contact_info, activity_type
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s )
    """, (
        activity_name, description, activity_day, start_time, end_time, location,
        organizer, contact_info, activity_type
    ))

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("activities.activities"))

# =========================
# UPDATE ACTIVITIES
# =========================
@activities_bp.route("/update", methods=["POST"])
def update_activities():
    db = get_db()
    cursor = db.cursor()

    # Get all form data
    activity_id = request.form.get("activity_id")
    activity_name = request.form.get("activity_name")
    description = request.form.get("description")
    activity_day = request.form.get("activity_day")
    start_time = request.form.get("start_time")
    end_time = request.form.get("end_time")
    location = request.form.get("location")
    organizer = request.form.get("organizer")
    contact_info = request.form.get("contact_info")
    activity_type = request.form.get("activity_type")
    

    # Update database
    cursor.execute("""
        UPDATE church_activities SET
            activity_name=%s,
            description=%s,
            activity_day=%s,
            start_time=%s,
            end_time=%s,
            location=%s,
            organizer=%s,
            contact_info=%s,
            activity_type=%s
            
        WHERE activity_id=%s
    """, (
        activity_name, description, activity_day, start_time, end_time, location,
        organizer, contact_info, activity_type, activity_id
    ))

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("activities.activities"))

# =========================
# DELETE ACTIVITIES
# =========================
@activities_bp.route("/delete/<int:activity_id>")
def delete_activities(activity_id):
    db = get_db()
    cursor = db.cursor()

    cursor.execute("DELETE FROM church_activities WHERE activity_id=%s", (activity_id,))
    db.commit()

    cursor.close()
    db.close()

    return redirect(url_for("activities.activities"))
