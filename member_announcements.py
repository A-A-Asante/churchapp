from flask import Blueprint, render_template
from db import get_db
from datetime import timedelta

member_announcements_bp = Blueprint("member_announcements", __name__)

@member_announcements_bp.route("/member_announcements")
def member_announcements():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    query = """
        SELECT * FROM announcements
        WHERE DATE_ADD(announcement_date, INTERVAL 2 DAY) >= NOW()
        ORDER BY announcement_date DESC
    """
    cursor.execute(query)
    member_announcements = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template(
        "member_announcements.html",
        member_announcements=member_announcements,
        timedelta=timedelta  # pass timedelta to Jinja
    )