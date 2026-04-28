from flask import Blueprint, render_template, request, redirect, url_for
from db import get_db

attendances_bp = Blueprint("attendances", __name__)

# =========================
# VIEW attendance
# =========================
@attendances_bp.route("/attendances")
def attendances():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM attendance ORDER BY attendance_date DESC")
    attendances = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("attendances.html", attendances=attendances)

# =========================
# ADD attendance
# =========================
@attendances_bp.route("/add", methods=["POST"])
def add_attendance():
    db = get_db()
    cursor = db.cursor()

    # Get all form data
    attendance_date = request.form.get("attendance_date")
    males_present = request.form.get("males_present")
    females_present = request.form.get("females_present")
    created_at =("created_at")


    # Insert into database
    cursor.execute("""
        INSERT INTO attendance (
            attendance_date, males_present, females_present, total_present
        ) VALUES (%s, %s, %s, %s)
    """, (
        attendance_date, males_present, females_present, created_at
    ))

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("attendances.attendances"))

# =========================
# UPDATE attendance
# =========================
@attendances_bp.route("/update", methods=["POST"])
def update_attendance():
    db = get_db()
    cursor = db.cursor()

    # Get all form data
    id = request.form.get("id")
    attendance_date = request.form.get("attendance_date")
    males_present = request.form.get("males_present")
    females_present = request.form.get("females_present")


    # Update database
    cursor.execute("""
        UPDATE attendance SET
            attendance_date=%s,
            males_present=%s,
            females_present=%s
            
        WHERE id=%s
    """, (
        attendance_date, males_present, females_present, id
    ))

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("attendances.attendances"))

# =========================
# DELETE attendance
# =========================
@attendances_bp.route("/delete/<int:id>")
def delete_attendance(id):
    db = get_db()
    cursor = db.cursor()

    cursor.execute("DELETE FROM attendance WHERE id=%s", (id,))
    db.commit()

    cursor.close()
    db.close()

    return redirect(url_for("attendances.attendances"))
