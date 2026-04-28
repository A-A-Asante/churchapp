from flask import Blueprint, render_template, request, redirect, url_for
from db import get_db

income_bp = Blueprint("income_expenses", __name__)

# =========================
# VIEW + FILTER
# =========================
@income_bp.route("/income_expenses")
def income_expenses():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    category  = request.args.get("category")
    from_date = request.args.get("from_date")
    to_date   = request.args.get("to_date")

    # Base query
    query = "SELECT * FROM income_expense WHERE 1=1"
    params = []

    # Apply filters if present
    if category:
        query += " AND category = %s"
        params.append(category)

    if from_date:
        query += " AND entryDate >= %s"
        params.append(from_date)

    if to_date:
        query += " AND entryDate <= %s"
        params.append(to_date)

    query += " ORDER BY id DESC"

    cursor.execute(query, params)
    records = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template(
        "income_expenses.html",
        records=records,
        category=category,
        from_date=from_date,
        to_date=to_date
    )

# =========================
# ADD
# =========================
@income_bp.route("/income_expenses/add", methods=["POST"])
def add_income():
    db = get_db()
    cursor = db.cursor()

    cursor.execute("""
        INSERT INTO income_expense
        (item, category, entryDate, amount, receivedBy, recordedBy, dataDate)
        VALUES (%s, %s, %s, %s, %s, %s, NOW())
    """, (
        request.form["item"],
        request.form["category"],
        request.form["entryDate"],
        request.form["amount"],
        request.form["receivedBy"],
        request.form["recordedBy"]
    ))

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("income.income_expenses"))

# =========================
# UPDATE
# =========================
@income_bp.route("/income_expenses/update", methods=["POST"])
def update_income():
    db = get_db()
    cursor = db.cursor()

    cursor.execute("""
        UPDATE income_expense SET
            item=%s,
            category=%s,
            entryDate=%s,
            amount=%s,
            receivedBy=%s,
            recordedBy=%s
        WHERE id=%s
    """, (
        request.form["item"],
        request.form["category"],
        request.form["entryDate"],
        request.form["amount"],
        request.form["receivedBy"],
        request.form["recordedBy"],
        request.form["id"]  
    ))

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("income.income_expenses"))

# =========================
# DELETE
# =========================
@income_bp.route("/income_expenses/delete", methods=["POST"])
def delete_income():
    db = get_db()
    cursor = db.cursor()

    cursor.execute(
        "DELETE FROM income_expense WHERE id=%s",
        (request.form["delete_id"],)
    )

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("income.income_expenses"))
