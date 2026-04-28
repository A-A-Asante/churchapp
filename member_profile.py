import os
from flask import Blueprint, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename
from db import get_db

member_profile_bp = Blueprint("member_profile", __name__)

# =========================
# CONFIGURATION
# =========================
UPLOAD_FOLDER = "static/media"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)


def allowed_file(filename):
    return "." in filename and \
           filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# =========================
# VIEW MEMBERS
# =========================
@member_profile_bp.route("/member_profile")
def member_profile():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM member")
    members = cursor.fetchall()

    cursor.execute("SELECT * FROM maingroups")
    groups = cursor.fetchall()

    cursor.execute("SELECT * FROM member_groups")
    member_groups = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template(
        "member_profile.html",
        members=members,
        groups=groups,
        member_groups=member_groups
    )


# =========================
# UPDATE MEMBER
# =========================
@member_profile_bp.route("/update", methods=["POST"])
def update_member():
    db = get_db()
    cursor = db.cursor()

    memberId = request.form.get("memberId")

    fname = request.form.get("fname")
    surname = request.form.get("surname")
    gender = request.form.get("gender")
    bloodType = request.form.get("bloodType")
    marital_status = request.form.get("marital_status")
    birthDate = request.form.get("birthDate")
    contactOne = request.form.get("contactOne")
    contactTwo = request.form.get("contactTwo")
    townOfResidence = request.form.get("townOfResidence")
    joinDate = request.form.get("joinDate")
    level = request.form.get("level")
    contactPerson = request.form.get("contactPerson")
    personContact = request.form.get("personContact")
    relationToPerson = request.form.get("relationToPerson")

    # ================================
    # ✅ GET SELECTED GROUPS
    # ================================
    group_ids = request.form.getlist("groupName[]")
    clean_group_ids = [int(gid) for gid in group_ids if gid.isdigit()]

    # ================================
    # IMAGE UPLOAD
    # ================================
    file = request.files.get("picture")
    image_filename = None

    if file and file.filename != "":
        if allowed_file(file.filename):

            filename = secure_filename(file.filename)
            ext = filename.rsplit(".", 1)[1].lower()
            image_filename = f"member_{memberId}.{ext}"

            filepath = os.path.join(UPLOAD_FOLDER, image_filename)
            file.save(filepath)

            cursor.execute("""
                UPDATE member SET
                    fname=%s,
                    surname=%s,
                    gender=%s,
                    bloodType=%s,
                    marital_status=%s,
                    birthDate=%s,
                    contactOne=%s,
                    contactTwo=%s,
                    townOfResidence=%s,
                    joinDate=%s,
                    level=%s,
                    contactPerson=%s,
                    personContact=%s,
                    relationToPerson=%s
                WHERE memberId=%s
            """, (
                fname, surname, gender, bloodType, marital_status,
                birthDate, contactOne, contactTwo, townOfResidence,
                joinDate, level, contactPerson, personContact,
                relationToPerson, memberId
            ))

        else:
            return "Invalid image type", 400

    else:
        cursor.execute("""
            UPDATE member SET
                fname=%s,
                surname=%s,
                gender=%s,
                bloodType=%s,
                marital_status=%s,
                birthDate=%s,
                contactOne=%s,
                contactTwo=%s,
                townOfResidence=%s,
                joinDate=%s,
                level=%s,
                contactPerson=%s,
                personContact=%s,
                relationToPerson=%s
            WHERE memberId=%s
        """, (
            fname, surname, gender, bloodType, marital_status,
            birthDate, contactOne, contactTwo, townOfResidence,
            joinDate, level, contactPerson, personContact,
            relationToPerson, memberId
        ))

    # ==================================
    # ✅ UPDATE MEMBER_GROUPS TABLE
    # ==================================

    # Remove old groups
    cursor.execute(
        "DELETE FROM member_groups WHERE memberId = %s",
        (memberId,)
    )

    # Insert new groups
    for gid in clean_group_ids:
        cursor.execute(
            "INSERT INTO member_groups (memberId, group_id) VALUES (%s, %s)",
            (memberId, gid)
        )

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("member_profile.member_profile"))