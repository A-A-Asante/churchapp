import os
from flask import Blueprint, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename
from db import get_db

bible_studies_bp = Blueprint("bible_studies", __name__)

# =========================
# FILE UPLOAD CONFIG
# =========================
UPLOAD_FOLDER = os.path.join("static", "uploads", "materials")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# =========================
# VIEW BIBLE STUDIES
# =========================
@bible_studies_bp.route("/bible_studies")
def bible_studies():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM bible_studies ORDER BY study_id DESC")
    bible_studies = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("bible_studies.html", bible_studies=bible_studies)

# =========================
# ADD BIBLE STUDY
# =========================
@bible_studies_bp.route("/add", methods=["POST"])
def add_bible_studies():
    db = get_db()
    cursor = db.cursor()

    # FORM DATA
    topic = request.form.get("topic")
    scripture_reference = request.form.get("scripture_reference")
    teacher = request.form.get("teacher")
    study_date = request.form.get("study_date")
    start_time = request.form.get("start_time")
    end_time = request.form.get("end_time")
    location = request.form.get("location")
    summary = request.form.get("summary")
    audience = request.form.get("audience")

    # FILE UPLOAD
    file = request.files.get("materials")
    materials = None

    if file and file.filename:
        filename = secure_filename(file.filename)
        file.save(os.path.join(UPLOAD_FOLDER, filename))
        materials = filename

    # INSERT
    cursor.execute("""
        INSERT INTO bible_studies (
            topic, scripture_reference, teacher, study_date,
            start_time, end_time, location, summary, audience, materials
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        topic, scripture_reference, teacher, study_date,
        start_time, end_time, location, summary, audience, materials
    ))

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("bible_studies.bible_studies"))

# =========================
# UPDATE BIBLE STUDY
# =========================
@bible_studies_bp.route("/update", methods=["POST"])
def update_bible_studies():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    # FORM DATA
    study_id = request.form.get("study_id")
    topic = request.form.get("topic")
    scripture_reference = request.form.get("scripture_reference")
    teacher = request.form.get("teacher")
    study_date = request.form.get("study_date")
    start_time = request.form.get("start_time")
    end_time = request.form.get("end_time")
    location = request.form.get("location")
    summary = request.form.get("summary")
    audience = request.form.get("audience")

    # GET EXISTING FILE
    cursor.execute(
        "SELECT materials FROM bible_studies WHERE study_id=%s",
        (study_id,)
    )
    old = cursor.fetchone()
    materials = old["materials"]

    # NEW FILE (OPTIONAL)
    file = request.files.get("materials")
    if file and file.filename:
        filename = secure_filename(file.filename)
        file.save(os.path.join(UPLOAD_FOLDER, filename))
        materials = filename

    # UPDATE
    cursor.execute("""
        UPDATE bible_studies SET
            topic=%s,
            scripture_reference=%s,
            teacher=%s,
            study_date=%s,
            start_time=%s,
            end_time=%s,
            location=%s,
            summary=%s,
            audience=%s,
            materials=%s
        WHERE study_id=%s
    """, (
        topic, scripture_reference, teacher, study_date,
        start_time, end_time, location, summary, audience,
        materials, study_id
    ))

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("bible_studies.bible_studies"))

# =========================
# DELETE BIBLE STUDY
# =========================
@bible_studies_bp.route("/delete/<int:study_id>")
def delete_bible_studies(study_id):
    db = get_db()
    cursor = db.cursor()

    cursor.execute(
        "DELETE FROM bible_studies WHERE study_id=%s",
        (study_id,)
    )
    db.commit()

    cursor.close()
    db.close()

    return redirect(url_for("bible_studies.bible_studies"))
