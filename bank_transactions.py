from flask import Blueprint, render_template, request, redirect, url_for
from db import get_db
from datetime import datetime

bank_transactions_bp = Blueprint("bank_transactions", __name__)

# =====================================================
# RECALCULATE BALANCES
# =====================================================
def recalculate_balances(bank_id):
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT id, entryType, amount
        FROM bank_transaction
        WHERE bank_id = %s
        ORDER BY transactionDate, id
    """, (bank_id,))

    transactions = cursor.fetchall()
    running_balance = 0

    for txn in transactions:
        if txn["entryType"] == "Deposit":
            running_balance += float(txn["amount"])
        else:
            running_balance -= float(txn["amount"])

        cursor.execute("""
            UPDATE bank_transaction
            SET balance = %s
            WHERE id = %s
        """, (running_balance, txn["id"]))

    db.commit()
    cursor.close()
    db.close()


# =====================================================
# VIEW TRANSACTIONS
# =====================================================
@bank_transactions_bp.route("/transactions")
def transactions():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT t.*, b.bank_name, b.account_number
        FROM bank_transaction t
        JOIN bank b ON t.bank_id = b.id
        ORDER BY t.id DESC
    """)
    transactions = cursor.fetchall()

    cursor.execute("SELECT id, bank_name, account_number FROM bank ORDER BY bank_name")
    banks = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("bank_transactions.html",
                           transactions=transactions,
                           banks=banks)


# =====================================================
# ADD TRANSACTION
# =====================================================
@bank_transactions_bp.route("/transactions/add", methods=["POST"])
def add_transaction():
    db = get_db()
    cursor = db.cursor()

    bank_id = int(request.form["bank_id"])
    entryType = request.form["entryType"]
    amount = float(request.form["amount"])
    madeBy = request.form["madeBy"]
    recordedBy = request.form["recordedBy"]
    transactionDate = request.form["transactionDate"]

    cursor.execute("""
        INSERT INTO bank_transaction
        (bank_id, entryType, amount, madeBy, recordedBy, transactionDate)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (bank_id, entryType, amount, madeBy, recordedBy, transactionDate))

    db.commit()
    cursor.close()
    db.close()

    recalculate_balances(bank_id)

    return redirect(url_for("bank_transactions.transactions"))


# =====================================================
# UPDATE TRANSACTION
# =====================================================
@bank_transactions_bp.route("/transactions/update", methods=["POST"])
def update_transaction():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    txn_id = int(request.form["id"])
    new_bank_id = int(request.form["bank_id"])
    entryType = request.form["entryType"]
    amount = float(request.form["amount"])
    madeBy = request.form["madeBy"]
    recordedBy = request.form["recordedBy"]
    transactionDate = request.form["transactionDate"]

    cursor.execute("SELECT bank_id FROM bank_transaction WHERE id=%s", (txn_id,))
    old_bank_id = cursor.fetchone()["bank_id"]

    cursor.execute("""
        UPDATE bank_transaction SET
            bank_id=%s,
            entryType=%s,
            amount=%s,
            madeBy=%s,
            recordedBy=%s,
            transactionDate=%s
        WHERE id=%s
    """, (new_bank_id, entryType, amount, madeBy, recordedBy, transactionDate, txn_id))

    db.commit()
    cursor.close()
    db.close()

    recalculate_balances(old_bank_id)

    if new_bank_id != old_bank_id:
        recalculate_balances(new_bank_id)

    return redirect(url_for("bank_transactions.transactions"))


# =====================================================
# DELETE TRANSACTION
# =====================================================
@bank_transactions_bp.route("/transactions/delete/<int:id>")
def delete_transaction(id):
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT bank_id FROM bank_transaction WHERE id=%s", (id,))
    txn = cursor.fetchone()

    if txn:
        bank_id = txn["bank_id"]
        cursor.execute("DELETE FROM bank_transaction WHERE id=%s", (id,))
        db.commit()
        cursor.close()
        db.close()
        recalculate_balances(bank_id)
    else:
        cursor.close()
        db.close()

    return redirect(url_for("bank_transactions.transactions"))