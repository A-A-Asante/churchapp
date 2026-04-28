from flask import Blueprint, render_template, request, redirect, url_for
from db import get_db

banks_bp = Blueprint("banks", __name__)

# =========================
# VIEW BANK
# =========================
@banks_bp.route("/banks")
def banks():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM bank ORDER BY id DESC")
    banks = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("banks.html", banks=banks)

# =========================
# ADD BANK
# =========================
@banks_bp.route("/add", methods=["POST"])
def add_banks():
    db = get_db()
    cursor = db.cursor()

    # Get all form data
    bank_name = request.form.get("bank_name")
    branch = request.form.get("branch")
    account_number = request.form.get("account_number")
    account_name = request.form.get("account_name")
    created_at =("created_at")


    # Insert into database
    cursor.execute("""
        INSERT INTO bank (
            bank_name, branch,  account_number, account_name, created_at
        ) VALUES (%s, %s, %s,  %s, %s)
    """, (
        bank_name, branch,  account_number, account_name, created_at
    ))

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("banks.banks"))

# =========================
# UPDATE BANK
# =========================
@banks_bp.route("/update", methods=["POST"])
def update_banks():
    db = get_db()
    cursor = db.cursor()

    # Get all form data
    id = request.form.get("id")
    bank_name = request.form.get("bank_name")
    branch = request.form.get("branch")
    account_number = request.form.get("account_number")
    account_name = request.form.get("account_name")
    created_at =("created_at")


    # Update database
    cursor.execute("""
        UPDATE bank SET
            bank_name=%s,
            branch=%s,
            account_number=%s,
            account_name=%s,
            created_at=%s
            
        WHERE id=%s
    """, (
        bank_name, branch, account_number, account_name, created_at, id
    ))

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("banks.banks"))

# =========================
# DELETE BANK
# =========================
@banks_bp.route("/delete/<int:id>")
def delete_banks(id):
    db = get_db()
    cursor = db.cursor()

    cursor.execute("DELETE FROM bank WHERE id=%s", (id,))
    db.commit()

    cursor.close()
    db.close()

    return redirect(url_for("banks.banks"))
