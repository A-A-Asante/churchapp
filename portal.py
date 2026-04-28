from flask import Flask, render_template, request, redirect, url_for, session, flash, make_response, jsonify
from flask_socketio import SocketIO, emit, join_room, leave_room
from functools import wraps
from db import get_db
from datetime import datetime, timedelta
import time
import os


portal = Flask(__name__)
portal.secret_key = "your_secret_key_here"  # change in production


# 🔥 FIXED: SocketIO with proper session support
socketio = SocketIO(portal, cors_allowed_origins="*", logger=True, engineio_logger=True,
                    manage_session=False, cookie_path='/socket.io')

# ✅ BYPASS connect check - let chat events handle auth
@socketio.on('connect')
def handle_connect():
    """Allow connection, auth checked in events"""
    print(f"✅ SocketIO connected: {request.sid[:8]}...")
    emit('connected', {'message': 'Welcome to chat!'})


# =========================
# ACTIVE USERS TRACKING
# =========================
active_users = {}  # {memberId: last_seen_timestamp}
HEARTBEAT_TIMEOUT = 120  # 2 minutes


def get_active_status(memberId):
    """Check if member is active (seen in last 2 minutes)"""
    if memberId not in active_users:
        return False
    return (time.time() - active_users[memberId]) < HEARTBEAT_TIMEOUT


# =========================
# CHAT MESSAGES STORAGE (In-memory for demo)
# =========================
chat_messages = {}  # {room: [messages]}


# =========================
# BLUEPRINT IMPORTS
# =========================
from alumni import alumni_bp
from members_payment import members_payment_bp
from member_profile import member_profile_bp
from member_announcements import member_announcements_bp
from member_activities import member_activities_bp
from member_events import member_events_bp
from member_group import member_group_bp
from member_bs import member_bs_bp


# =========================
# REGISTER BLUEPRINTS
# =========================
portal.register_blueprint(alumni_bp)
portal.register_blueprint(members_payment_bp, url_prefix="/members_payment")
portal.register_blueprint(member_profile_bp, url_prefix="/member_profile")
portal.register_blueprint(member_announcements_bp, url_prefix="/member_announcements")
portal.register_blueprint(member_activities_bp, url_prefix="/member_activities")
portal.register_blueprint(member_events_bp, url_prefix="/member_events")
portal.register_blueprint(member_group_bp, url_prefix="/member_group")
portal.register_blueprint(member_bs_bp, url_prefix="/member_bs")


# =========================
# NO CACHE (PREVENT BACK BUTTON ACCESS)
# =========================
@portal.after_request
def add_no_cache_headers(response):
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response


# =========================
# LOGIN REQUIRED (STRICT)
# =========================
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("memberId") is None or session.get("level") is None:
            session.clear()
            flash("Please sign in to access the portal", "warning")
            return redirect(url_for("signin"))
        return f(*args, **kwargs)
    return decorated_function


# =========================
# LEVEL REQUIRED (STRICT)
# =========================
def level_required(*allowed_levels):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if session.get("memberId") is None:
                session.clear()
                flash("Please sign in first", "warning")
                return redirect(url_for("signin"))

            if session.get("level") not in allowed_levels:
                flash("You do not have access to this page", "danger")
                return redirect(url_for("portal_home"))

            return f(*args, **kwargs)
        return decorated_function
    return decorator


# =========================
# LIVE CHAT SOCKETIO EVENTS
# =========================
@socketio.on('join_chat')
def on_join_chat(data):
    """User joins level-specific chat room"""
    memberId = session.get('memberId')
    level = session.get('level')
    surname = session.get('surname', 'Anonymous')
    
    print(f"🔍 JOIN attempt - memberId: {memberId}, level: {level}")
    
    if not memberId or not level:
        print("❌ JOIN rejected - no session")
        emit('error', {'message': 'Please login first'})
        return
    
    # Create room for this level
    room = f"{level}_chat"
    join_room(room)
    
    # Initialize chat history for room if needed
    if room not in chat_messages:
        chat_messages[room] = []
    
    # Send chat history to new user
    emit('chat_history', {'messages': chat_messages[room]})
    
    # Notify others
    emit('chat_status', {
        'message': f'{surname} ({memberId}) joined the chat',
        'type': 'join'
    }, room=room)
    
    print(f"✅ {surname} joined {room}")


@socketio.on('leave_chat')
def on_leave_chat(data):
    """User leaves chat room"""
    memberId = session.get('memberId')
    level = session.get('level')
    surname = session.get('surname', 'Anonymous')
    
    room = f"{level}_chat"
    leave_room(room)
    
    emit('chat_status', {
        'message': f'{surname} ({memberId}) left the chat',
        'type': 'leave'
    }, room=room)


@socketio.on('send_message')
def handle_message(data):
    """Handle incoming chat message"""
    memberId = session.get('memberId')
    level = session.get('level')
    surname = session.get('surname', 'Anonymous')
    
    print(f"📨 MESSAGE from {memberId}: {data.get('message', '[empty]')}")
    
    if not memberId or not level:
        print("❌ MESSAGE rejected - no session")
        emit('error', {'message': 'Not authenticated'})
        return
    
    message = data.get('message', '').strip()
    if not message or len(message) > 500:
        emit('error', {'message': 'Invalid message'})
        return
    
    room = f"{level}_chat"
    timestamp = datetime.now().strftime('%H:%M')
    
    # Store message
    message_data = {
        'memberId': memberId,
        'surname': surname,
        'message': message,
        'timestamp': timestamp,
        'is_active': get_active_status(memberId)
    }
    
    chat_messages[room].append(message_data)
    # Keep only last 100 messages
    if len(chat_messages[room]) > 100:
        chat_messages[room] = chat_messages[room][-100:]
    
    # Broadcast to room
    print(f"📤 Broadcasting to {room}: {len(chat_messages[room])} messages")
    emit('receive_message', message_data, room=room, include_self=True)


@socketio.on('disconnect')
def handle_disconnect():
    """Handle user disconnect"""
    print('👋 Client disconnected')


# =========================
# SIGN IN (WITH ACTIVITY TRACKING)
# =========================
from werkzeug.security import check_password_hash

@portal.route("/signin", methods=["GET", "POST"])
def signin():
    if session.get("memberId"):
        return redirect(url_for("portal_home"))

    if request.method == "POST":
        memberId = request.form.get("memberId")
        password = request.form.get("password")

        if not memberId or not password:
            flash("Member ID and Password are required", "danger")
            return render_template("signin.html")

        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            "SELECT memberId, level, password, surname, fname FROM member WHERE memberId = %s LIMIT 1",
            (memberId,)
        )
        member = cursor.fetchone()

        # ✅ Check hashed password
        if member and check_password_hash(member["password"], password):
            # Clean session
            session.clear()
            session["memberId"] = member["memberId"]
            session["level"] = member["level"]
            session["surname"] = member["surname"]

            # Mark as online and update activity
            cursor.execute(
                "UPDATE member SET is_active = TRUE, last_active = NOW() WHERE memberId = %s",
                (memberId,)
            )
            db.commit()

            # Update in-memory tracking
            active_users[member["memberId"]] = time.time()

            flash("Welcome to the Members Portal", "success")
            return redirect(url_for("portal_home"))

        flash("Invalid Member ID or Password", "danger")

    return render_template("signin.html")
# =========================
# HEARTBEAT ENDPOINT
# =========================
@portal.route("/heartbeat", methods=["POST"])
@login_required
def heartbeat():
    """Keep user marked as active"""
    memberId = session.get("memberId")
    active_users[memberId] = time.time()
    
    # Update database periodically (every 10 minutes)
    if time.time() % 600 < 30:
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "UPDATE member SET last_active = NOW(), is_active = TRUE WHERE memberId = %s",
            (memberId,)
        )
        db.commit()
    
    return jsonify({"status": "active", "timestamp": time.time()})


# =========================
# ACTIVE MEMBERS API
# =========================
@portal.route("/api/active-members")
def active_members_api():
    """Get real-time active members for alumni page"""
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    cursor.execute("""
        SELECT memberId, surname, fname, commonName, contactOne, contactTwo, 
               townOfResidence, gps, marital_status, relationToPerson, 
               is_active, last_active
        FROM member 
        WHERE level = 'Completed'
        ORDER BY last_active DESC
    """)
    members = cursor.fetchall()
    
    # Enhance with real-time status
    for member in members:
        member['is_active'] = get_active_status(member['memberId'])
        if not member['is_active'] and member['last_active']:
            member['last_seen'] = member['last_active']
    
    return jsonify(members)


# =========================
# PORTAL HOME (FULLY LOCKED)
# =========================
@portal.route("/")
@login_required
@level_required("L100", "L200", "L300", "L400", "Completed")
def portal_home():
    # Send heartbeat on page load
    memberId = session["memberId"]
    active_users[memberId] = time.time()
    
    level = session["level"]
    template = "portal_home.html" if level == "Completed" else "portal.html"
    
    return render_template(
        template,
        memberId=session["memberId"],
        level=session["level"]
    )


# =========================
# LEVEL-SPECIFIC ROUTES
# =========================
@portal.route("/l100")
@login_required
@level_required("L100")
def l100():
    active_users[session["memberId"]] = time.time()
    return render_template("portal.html", level="L100")


@portal.route("/completed")
@login_required
@level_required("Completed")
def completed():
    active_users[session["memberId"]] = time.time()
    return render_template("alumni.html", level="Completed")


# =========================
# LOGOUT (MARK OFFLINE)
# =========================
@portal.route("/logout")
@login_required
def logout():
    memberId = session.get("memberId")
    
    # MARK AS OFFLINE
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "UPDATE member SET is_active = FALSE, last_active = NOW() WHERE memberId = %s",
        (memberId,)
    )
    db.commit()
    
    # Remove from active tracking
    if memberId in active_users:
        del active_users[memberId]
    
    session.clear()
    flash("You have been logged out. Please sign in again.", "success")
    return redirect(url_for("signin"))


# =========================
# RUN MEMBERS PORTAL WITH SOCKETIO
# =========================
if __name__ == "__main__":
    socketio.run(portal, host="0.0.0.0", port=5003, debug=True, allow_unsafe_werkzeug=True)
