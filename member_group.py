from flask import Blueprint, render_template, session
from db import get_db

member_group_bp = Blueprint("member_group", __name__)

# =========================
# VIEW MEMBER GROUPS
# =========================
@member_group_bp.route("/member_group")
def member_group():

    # Ensure session variable exists (same as PHP)
    if "memberId" not in session:
        return "Member ID not found in session.", 403

    member_id = session["memberId"]

    db = get_db()
    cursor = db.cursor(dictionary=True)

    # Same query as PHP (but parameterized for security)
    query = """
        SELECT mg.groupName
        FROM maingroups mg
        JOIN member_groups mrg ON mrg.group_id = mg.id
        WHERE mrg.memberId = %s
    """

    cursor.execute(query, (member_id,))
    groups = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("member_group.html", groups=groups)