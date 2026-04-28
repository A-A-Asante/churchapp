from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from db import get_db

alumni_bp = Blueprint('alumni', __name__)


# =========================
# COMPLETED MEMBERS LIST
# =========================
@alumni_bp.route('/alumni')
def alumni():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT 
            memberId,
            surname,
            fname,
            commonName,
            gender,
            marital_status,
            townOfResidence,
            gps,
            contactOne,
            contactTwo,
            relationToPerson
        FROM member
        WHERE level = 'Completed'
        ORDER BY surname, fname
        """
    )

    members = cursor.fetchall()
    return render_template('alumni.html', members=members)

# =========================
# UPDATE COMPLETED MEMBER VIA MODAL
# =========================
@alumni_bp.route('/alumni/update/<int:memberId>', methods=['POST'])
def update_alumni(memberId):
    form = request.form

    db = get_db()
    cursor = db.cursor()

    cursor.execute(
        """
        UPDATE member SET
            surname = %s,
            fname = %s,
            commonName = %s,
            marital_status = %s,
            contactOne = %s,
            contactTwo = %s,
            townOfResidence = %s,
            gps = %s,
            relationToPerson = %s
        WHERE memberId = %s
        """,
        (
            form.get('surname'),
            form.get('fname'),
            form.get('commonName'),
            form.get('marital_status'),
            form.get('contactOne'),
            form.get('contactTwo'),
            form.get('townOfResidence'),
            form.get('gps'),
            form.get('relationToPerson'),
            memberId
        )
    )
    db.commit()
    flash('Member details updated successfully', 'success')
    return redirect(url_for('alumni.alumni'))


