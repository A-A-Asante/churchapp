from flask import Blueprint, render_template, request, redirect, url_for, session
from db import get_db

board_bp = Blueprint("board", __name__)

# =========================
# VIEW BOARD MEMBERS
# =========================
@board_bp.route("/board")
def board():
    
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM church_board ORDER BY id DESC")
    results = cursor.fetchall()

    cursor.execute("SELECT * FROM member ORDER BY memberId ASC")
    members = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template(
        "board.html",
        results=results,
        members=members
    )

# =========================
# ADD BOARD MEMBER
# =========================
@board_bp.route("/board/add", methods=["POST"])
def add_board():
    

    db = get_db()
    cursor = db.cursor(dictionary=True)

    memberid = request.form.get("memberid")
    positions = request.form.get("positions")

    # Get member details
    cursor.execute("""
        SELECT CONCAT(fname,' ',surname) AS fullName, contactOne
        FROM member WHERE memberId=%s LIMIT 1
    """, (memberid,))
    member = cursor.fetchone()

    if member:
        cursor.execute("""
            INSERT INTO church_board (positions, memberid, memberName, contact)
            VALUES (%s, %s, %s, %s)
        """, (
            positions,
            memberid,
            member["fullName"],
            member["contactOne"]
        ))
        db.commit()

    cursor.close()
    db.close()

    return redirect(url_for("board.board"))

# =========================
# UPDATE BOARD MEMBER
# =========================
@board_bp.route("/board/update", methods=["POST"])
def update_board():
    

    db = get_db()
    cursor = db.cursor()

    id = request.form.get("id")
    positions = request.form.get("positions")

    cursor.execute("""
        UPDATE church_board SET positions=%s WHERE id=%s
    """, (positions, id))

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("board.board"))

# =========================
# DELETE BOARD MEMBER
# =========================
@board_bp.route("/board/delete/<int:id>")
def delete_board(id):

    db = get_db()
    cursor = db.cursor()

    cursor.execute("DELETE FROM church_board WHERE id=%s", (id,))
    db.commit()

    cursor.close()
    db.close()

    return redirect(url_for("board.board"))
