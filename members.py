from flask import Blueprint, render_template, request, redirect, url_for
from db import get_db

members_bp = Blueprint("members", __name__)

# =========================
# VIEW MEMBERS
# =========================
@members_bp.route("/members")
def members():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM member")
    members = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("members.html", members=members)

# =========================
# ADD MEMBER
# =========================
@members_bp.route("/add", methods=["POST"])
def add_member():
    db = get_db()
    cursor = db.cursor()

    # Get all form data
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

    # Insert into database
    cursor.execute("""
        INSERT INTO member (
            fname, surname, gender, bloodType, marital_status, birthDate, 
            contactOne, contactTwo, townOfResidence, joinDate, level, 
            contactPerson, personContact, relationToPerson
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        fname, surname, gender, bloodType, marital_status, birthDate,
        contactOne, contactTwo, townOfResidence, joinDate, level,
        contactPerson, personContact, relationToPerson
    ))

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("members.members"))

# =========================
# UPDATE MEMBER
# =========================
@members_bp.route("/update", methods=["POST"])
def update_member():
    db = get_db()
    cursor = db.cursor()

    # Get all form data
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

    # Update database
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
        fname, surname, gender, bloodType, marital_status, birthDate,
        contactOne, contactTwo, townOfResidence, joinDate, level,
        contactPerson, personContact, relationToPerson, memberId
    ))

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("members.members"))

# =========================
# DELETE MEMBER
# =========================
@members_bp.route("/delete/<int:memberId>")
def delete_member(memberId):
    db = get_db()
    cursor = db.cursor()

    cursor.execute("DELETE FROM member WHERE memberId=%s", (memberId,))
    db.commit()

    cursor.close()
    db.close()

    return redirect(url_for("members.members"))
