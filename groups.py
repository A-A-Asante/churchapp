from flask import Blueprint, render_template, request, redirect, url_for
from db import get_db

groups_bp = Blueprint("groups", __name__)

# =========================
# VIEW BANK
# =========================
@groups_bp.route("/groups")
def groups():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM maingroups ORDER BY id DESC")
    groups = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("groups.html", groups=groups)

# =========================
# ADD BANK
# =========================
@groups_bp.route("/add", methods=["POST"])
def add_groups():
    db = get_db()
    cursor = db.cursor()

    # Get all form data
    groupName = request.form.get("groupName")


    # Insert into database
    cursor.execute("""
        INSERT INTO maingroups (
            groupName
        ) VALUES (%s)
    """, (
        groupName
    ))

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("groups.groups"))

# =========================
# UPDATE BANK
# =========================
@groups_bp.route("/update", methods=["POST"])
def update_groups():
    db = get_db()
    cursor = db.cursor()

    # Get all form data
    id = request.form.get("id")
    groupName = request.form.get("groupName")



    # Update database
    cursor.execute("""
        UPDATE maingroups SET
            groupName=%s
                    
        WHERE id=%s
    """, (
        groupName, id
    ))

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("groups.groups"))

# =========================
# DELETE BANK
# =========================
@groups_bp.route("/delete/<int:id>")
def delete_groups(id):
    db = get_db()
    cursor = db.cursor()

    cursor.execute("DELETE FROM bank WHERE id=%s", (id,))
    db.commit()

    cursor.close()
    db.close()

    return redirect(url_for("groups.groups"))
