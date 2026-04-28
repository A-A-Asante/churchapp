from flask import Blueprint, render_template, url_for
from db import get_db
from datetime import datetime
import os

member_bs_bp = Blueprint("member_bs", __name__)

@member_bs_bp.route("/member_bs")
def member_bs():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    # Fetch all Bible studies ordered by date descending
    cursor.execute("SELECT * FROM bible_studies ORDER BY study_date DESC")
    studies = cursor.fetchall()
    cursor.close()
    db.close()

    for st in studies:
        # Format study date
        study_date = st.get("study_date")
        if study_date:
            try:
                if isinstance(study_date, str):
                    study_date = datetime.strptime(study_date, "%Y-%m-%d").date()
                st["study_date_formatted"] = study_date.strftime("%b %d, %Y")
            except Exception:
                st["study_date_formatted"] = "Unknown"
        else:
            st["study_date_formatted"] = "Unknown"

        # Format start and end times
        start_time = st.get("start_time")
        end_time = st.get("end_time")
        st["start_time_formatted"] = (
            datetime.strptime(str(start_time), "%H:%M:%S").strftime("%I:%M %p") 
            if start_time else "TBD"
        )
        st["end_time_formatted"] = (
            datetime.strptime(str(end_time), "%H:%M:%S").strftime("%I:%M %p") 
            if end_time else ""
        )

        # **Use database column 'materials' directly**
        file_name = st.get("materials")
        if file_name:
            st["file_path"] = url_for("static", filename=f"uploads/{file_name}")
            st["file_ext"] = os.path.splitext(file_name)[1].lower().replace(".", "")
        else:
            st["file_path"] = None
            st["file_ext"] = None

    return render_template("member_bs.html", studies=studies)