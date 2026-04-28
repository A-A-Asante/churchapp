from flask import Blueprint, render_template, request, redirect, url_for
from db import get_db

payment_items_bp = Blueprint("payment_items", __name__)

# =========================
# VIEW PAYMENT ITEM
# =========================
@payment_items_bp.route("/payment_items")
def payment_items():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM payment_items ORDER BY id DESC")
    banks = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("payment_items.html", banks=banks)

# =========================
# ADD PAYMENT ITEM
# =========================
@payment_items_bp.route("/add", methods=["POST"])
def add_payment_items():
    db = get_db()
    cursor = db.cursor()

    # Get all form data
    name = request.form.get("name")
    mandatory = request.form.get("mandatory")


    # Insert into database
    cursor.execute("""
        INSERT INTO bank (
            name, mandatory
        ) VALUES (%s, %s)
    """, (
        name, mandatory
    ))

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("payment_items.payment_items"))

# =========================
# UPDATE BANK
# =========================
@payment_items_bp.route("/update", methods=["POST"])
def update_payment_items():
    db = get_db()
    cursor = db.cursor()

    # Get all form data
    id = request.form.get("id")
    name = request.form.get("name")
    mandatory = request.form.get("mandatory")
  

    # Update database
    cursor.execute("""
        UPDATE payment_items SET
            name=%s,
            mandatory=%s
            
        WHERE id=%s
    """, (
        name, mandatory, id
    ))

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("payment_items.payment_items"))

# =========================
# DELETE BANK
# =========================
@payment_items_bp.route("/delete/<int:id>")
def delete_banks(id):
    db = get_db()
    cursor = db.cursor()

    cursor.execute("DELETE FROM bank WHERE id=%s", (id,))
    db.commit()

    cursor.close()
    db.close()

    return redirect(url_for("payment_items.payment_items"))
