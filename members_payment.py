from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from db import get_db
import uuid
import requests  # for API calls

members_payment_bp = Blueprint("members_payment", __name__)

# =========================
# VIEW MEMBERS (FOR PAYMENT)
# =========================
@members_payment_bp.route("/members_payment")
def members_payment():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    # Fetch all members (get memberId for payments)
    cursor.execute("SELECT memberId, fname, surname FROM member")
    members = cursor.fetchall()

    # Get payment items
    cursor.execute("SELECT name FROM payment_items ORDER BY name ASC")
    payment_items = cursor.fetchall()

    cursor.close()
    db.close()

    # Pass members and payment items to template
    return render_template("members_payment.html", members=members, payment_items=payment_items)


# =========================
# INITIATE PAYMENT
# =========================
@members_payment_bp.route("/make_payment", methods=["POST"])
def make_payment():
    # Get form data
    member_id = request.form.get("member_id")
    payment_type = request.form.get("payment_type")
    amount = float(request.form.get("amount"))
    channel = request.form.get("channel", "MOMO")
    
    if not member_id or not payment_type or not amount:
        flash("All fields are required", "danger")
        return redirect(url_for("members_payment.members_payment"))

    # Generate unique reference
    reference = str(uuid.uuid4())

    # Call the payment gateway API (placeholder function)
    payment_response = initiate_payment_gateway(amount, reference, channel)

    if payment_response.get("status") == "success":
        # Redirect user to gateway payment page
        return redirect(payment_response.get("payment_url"))
    else:
        flash("Failed to initiate payment. Try again.", "danger")
        return redirect(url_for("members_payment.members_payment"))


# =========================
# PAYMENT CALLBACK / WEBHOOK
# =========================
@members_payment_bp.route("/payment_callback", methods=["POST"])
def payment_callback():
    """
    Payment gateway calls this webhook after payment.
    The payload should contain: reference, status, member_id, payment_type, amount, channel
    """
    data = request.json

    reference = data.get("reference")
    status = data.get("status")  # "success" or "failed"
    member_id = data.get("member_id")
    payment_type = data.get("payment_type")
    amount = data.get("amount")
    channel = data.get("channel")
    payment_date = data.get("payment_date")  # optional, fallback to today

    if not reference or not member_id or not payment_type:
        return "Invalid callback", 400

    # Map gateway status to DB status
    db_status = "Completed" if status.lower() == "success" else "Pending"

    # Save payment record
    db = get_db()
    cursor = db.cursor()
    cursor.execute("""
        INSERT INTO member_payments (
            member_id,
            payment_type,
            amount,
            payment_date,
            status,
            reference,
            channel
        ) VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (
        member_id,
        payment_type,
        amount,
        payment_date or "NOW()",
        db_status,
        reference,
        channel
    ))
    db.commit()
    cursor.close()
    db.close()

    return "OK", 200


# =========================
# HELPER: INITIATE PAYMENT GATEWAY
# =========================
def initiate_payment_gateway(amount, reference, channel):
    """
    Placeholder: Call your payment provider API here.
    Return a dict with {status, payment_url}.
    For example, Flutterwave / MOMO API.
    """
    # Example: simulate a successful payment URL
    payment_url = f"/simulate_payment?ref={reference}&amount={amount}&channel={channel}"
    return {"status": "success", "payment_url": payment_url}
