from flask import Blueprint, render_template
from db import get_db
from datetime import datetime

member_activities_bp = Blueprint("member_activities", __name__)

# =========================
# VIEW CHURCH ACTIVITIES
# =========================
@member_activities_bp.route("/member_activities")
def member_activities():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    # Fetch all church activities ordered by activity_day ascending
    cursor.execute("SELECT * FROM church_activities ORDER BY activity_day ASC")
    activities = cursor.fetchall()

    cursor.close()
    db.close()

    # Process each activity for day name and formatted time
    for act in activities:
        # --- Day name ---
        act_day = act['activity_day']
        if isinstance(act_day, str) and act_day in ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']:
            # Already a weekday name
            act['day_name'] = act_day
        else:
            try:
                # Convert from date string or date object to weekday
                if isinstance(act_day, str):
                    act_day = datetime.strptime(act_day, "%Y-%m-%d").date()
                act['day_name'] = act_day.strftime("%A")
            except Exception:
                act['day_name'] = 'Unknown'

        # --- Start Time ---
        start_time = act.get('start_time')
        if start_time:
            try:
                act['start_time_formatted'] = datetime.strptime(str(start_time), "%H:%M:%S").strftime("%I:%M %p")
            except Exception:
                act['start_time_formatted'] = 'TBD'
        else:
            act['start_time_formatted'] = 'TBD'

        # --- End Time ---
        end_time = act.get('end_time')
        if end_time:
            try:
                act['end_time_formatted'] = datetime.strptime(str(end_time), "%H:%M:%S").strftime("%I:%M %p")
            except Exception:
                act['end_time_formatted'] = ''
        else:
            act['end_time_formatted'] = ''

    return render_template("member_activities.html", activities=activities)