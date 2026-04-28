from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_socketio import SocketIO
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from db import get_db
from datetime import datetime
import time
import os
import requests

registrations = Flask(__name__)
registrations.secret_key = "your_secret_key_here"
registrations.config['UPLOAD_FOLDER'] = "static/media"
os.makedirs(registrations.config['UPLOAD_FOLDER'], exist_ok=True)

socketio = SocketIO(registrations, cors_allowed_origins="*")

active_users = {}
HEARTBEAT_TIMEOUT = 120


# =========================
# HELPERS
# =========================
def format_ghana_phone(number):
    if not number:
        return False
    number = ''.join(filter(str.isdigit, number))
    if len(number) == 10 and number.startswith('0'):
        return '233' + number[1:]
    elif len(number) == 9:
        return '233' + number
    elif 9 <= len(number) <= 15:
        return number
    return False


def send_sms_arkesel(recipient, message, sender_id='ARKESEL'):
    api_key = 'YOUR_API_KEY'
    if not recipient:
        return {"status": "failed", "reason": "Invalid number"}

    data = {"sender": sender_id, "message": message, "recipients": [recipient]}

    try:
        response = requests.post(
            "https://sms.arkesel.com/api/v2/sms/send",
            json=data,
            headers={"api-key": api_key, "Content-Type": "application/json"}
        )
        return response.json()
    except Exception as e:
        return {"status": "failed", "error": str(e)}


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("memberId"):
            flash("Please login first", "warning")
            return redirect(url_for("signin"))
        return f(*args, **kwargs)
    return decorated


# =========================
# REGISTRATION
# =========================
@registrations.route('/register', methods=['GET', 'POST'])
def register_member():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    # Fetch groups for checkboxes
    cursor.execute("SELECT * FROM maingroups")
    main_groups = cursor.fetchall()

    if request.method == 'POST':
        try:
            form = request.form

            # =========================
            # MEMBER DETAILS
            # =========================
            surname = form.get('surname')
            fname = form.get('fname')
            common_name = form.get('commonName')
            gender = form.get('gender')
            blood_type = form.get('bloodType')
            marital_status = form.get('marital_status')
            birth_date = form.get('birthDate')
            contact_one = format_ghana_phone(form.get('contactOne'))
            contact_two = format_ghana_phone(form.get('contactTwo'))
            town = form.get('townOfResidence')
            gps = form.get('gps')
            join_date = form.get('joinDate')
            level = form.get('level')
            contact_person = form.get('contactPerson')
            person_contact = form.get('personContact')
            relation = form.get('relationToPerson')
            password = form.get('password')

            if not contact_one or not password:
                flash("Phone and password required", "danger")
                return redirect(url_for('register_member'))

            hashed_password = generate_password_hash(password)

            # =========================
            # GENERATE MEMBER ID
            # =========================
            year = datetime.now().year
            cursor.execute("SELECT * FROM member_counter WHERE key_name=%s", (year,))
            row = cursor.fetchone()

            if row:
                counter = row['key_value'] + 1
                cursor.execute("UPDATE member_counter SET key_value=%s WHERE key_name=%s", (counter, year))
            else:
                counter = 1
                cursor.execute("INSERT INTO member_counter(key_name,key_value) VALUES (%s,%s)", (year, counter))

            mem = f"{year}{str(counter).zfill(4)}"

            # =========================
            # IMAGE UPLOAD
            # =========================
            filename = None
            picture = request.files.get('picture')
            if picture and picture.filename:
                from werkzeug.utils import secure_filename
                allowed_ext = ['.png', '.jpg', '.jpeg', '.gif', '.webp']
                ext = os.path.splitext(picture.filename)[1].lower()
                if ext not in allowed_ext:
                    ext = '.png'
                filename = secure_filename(f"{mem}{ext}")
                picture.save(os.path.join(registrations.config['UPLOAD_FOLDER'], filename))

            # =========================
            # HANDLE GROUP CHECKBOXES
            # =========================
            group_ids = request.form.getlist('groupName[]')
            clean_group_ids = [int(gid) for gid in group_ids if gid.isdigit()]

            # =========================
            # INSERT MEMBER
            # =========================
            cursor.execute("""
                INSERT INTO member
                (memberId, password, surname, fname, commonName, gps, gender, bloodType,
                marital_status, birthDate, contactOne, contactTwo, townOfResidence,
                joinDate, level, contactPerson, personContact, relationToPerson)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (
                mem, hashed_password, surname, fname, common_name, gps,
                gender, blood_type, marital_status, birth_date,
                contact_one, contact_two, town, join_date, level,
                contact_person, person_contact, relation
            ))

            # =========================
            # INSERT INTO MEMBER_GROUPS
            # =========================
            for gid in clean_group_ids:
                cursor.execute("INSERT INTO member_groups (memberId, group_id) VALUES (%s,%s)", (mem, gid))

            db.commit()

            # =========================
            # SEND CONFIRMATION SMS
            # =========================
            message = f"Hello {fname}, your registration is successful.\nMember ID: {mem}"
            send_sms_arkesel(contact_one, message, sender_id='CASA APRADE')

            flash("Registration successful!", "success")
            return redirect(url_for('register_member'))

        except Exception as e:
            db.rollback()
            print("REGISTRATION ERROR:", e)
            flash("Registration failed. Check system logs.", "danger")
            return redirect(url_for('register_member'))

    return render_template('registrations.html', main_groups=main_groups)
# =========================
# RUN APP
# =========================
if __name__ == "__main__":
    socketio.run(registrations, host="0.0.0.0", port=5001, debug=True)