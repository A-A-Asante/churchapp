from flask import Blueprint, render_template
from db import get_db
from datetime import datetime

member_events_bp = Blueprint("member_events", __name__)

# =========================
# VIEW CHURCH EVENTS
# =========================
@member_events_bp.route("/member_events")
def member_events():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    # Fetch all events ordered by event_date ascending
    cursor.execute("SELECT * FROM church_events ORDER BY event_date ASC")
    events = cursor.fetchall()

    cursor.close()
    db.close()

    # Process each event for formatted date and time
    for ev in events:
        # --- Date formatting ---
        ev_date = ev.get('event_date')
        try:
            if isinstance(ev_date, str):
                ev_date = datetime.strptime(ev_date, "%Y-%m-%d").date()
            ev['date_formatted'] = ev_date.strftime("%a, %b %d, %Y")
        except Exception:
            ev['date_formatted'] = 'Unknown'

        # --- Start Time ---
        start_time = ev.get('start_time')
        if start_time:
            try:
                ev['start_time_formatted'] = datetime.strptime(str(start_time), "%H:%M:%S").strftime("%I:%M %p")
            except Exception:
                ev['start_time_formatted'] = 'TBD'
        else:
            ev['start_time_formatted'] = 'TBD'

        # --- End Time ---
        end_time = ev.get('end_time')
        if end_time:
            try:
                ev['end_time_formatted'] = datetime.strptime(str(end_time), "%H:%M:%S").strftime("%I:%M %p")
            except Exception:
                ev['end_time_formatted'] = ''
        else:
            ev['end_time_formatted'] = ''

    return render_template("member_events.html", events=events)