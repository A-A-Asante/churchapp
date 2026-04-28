from flask import Blueprint, render_template, request, Response
from db import get_db
from datetime import datetime, date, timedelta
import io
import os

from reportlab.lib.pagesizes import letter
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle,
    Paragraph, Spacer, Image
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

reports_bp = Blueprint("reports", __name__)

# ======================================================
# PERIOD DATE CALCULATOR
# ======================================================
def get_period_dates(period):
    today = date.today()

    if period == 'week':
        return today - timedelta(days=7), today
    elif period == 'month':
        return today.replace(day=1), today
    elif period == 'quarter':
        quarter = (today.month - 1) // 3 + 1
        year = today.year
        return (
            date(year, (quarter - 1) * 3 + 1, 1),
            date(year, quarter * 3, 1) - timedelta(days=1)
        )
    elif period == 'year':
        return date(today.year, 1, 1), date(today.year, 12, 31)

    return None, None


def get_period_display(period, from_date, to_date):
    today = date.today()

    if period == 'week':
        return f"WEEKLY INCOME STATEMENT (Week Ending {today.strftime('%d %B %Y')})"
    if period == 'month':
        return f"MONTHLY INCOME STATEMENT ({today.strftime('%B %Y')})"
    if period == 'quarter':
        q = (today.month - 1) // 3 + 1
        return f"QUARTERLY INCOME STATEMENT (Q{q} {today.year})"
    if period == 'year':
        return f"YEARLY INCOME STATEMENT ({today.year})"

    return f"INCOME STATEMENT ({from_date} to {to_date})"


# ======================================================
# SQL WHERE BUILDER
# ======================================================
def build_where_conditions(category, period, from_date, to_date):
    where = ["1=1"]
    params = []

    if category:
        where.append("category = %s")
        params.append(category)

    p_from, p_to = get_period_dates(period)
    if p_from and p_to:
        where.append("entryDate BETWEEN %s AND %s")
        params.extend([p_from, p_to])
    else:
        if from_date:
            where.append("entryDate >= %s")
            params.append(from_date)
        if to_date:
            where.append("entryDate <= %s")
            params.append(to_date)

    return where, params


# ======================================================
# HTML REPORT VIEW
# ======================================================
@reports_bp.route("/reports")
def reports():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    category  = request.args.get("category")
    period    = request.args.get("period")
    from_date = request.args.get("from_date")
    to_date   = request.args.get("to_date")

    where, params = build_where_conditions(category, period, from_date, to_date)

    cursor.execute(f"""
        SELECT *
        FROM income_expense
        WHERE {' AND '.join(where)}
        ORDER BY entryDate DESC, id DESC
    """, params)

    records = cursor.fetchall()
    cursor.close()
    db.close()

    return render_template(
        "reports.html",
        records=records,
        category=category,
        period=period,
        from_date=from_date,
        to_date=to_date
    )


# ======================================================
# PDF ROUTE
# ======================================================
@reports_bp.route("/reports/pdf")
def generate_pdf_report():
    buffer = generate_pdf_content()

    filename = f"casa_financial_report_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf"
    response = Response(buffer.getvalue(), mimetype="application/pdf")
    response.headers["Content-Disposition"] = f'inline; filename="{filename}"'
    return response


# ======================================================
# PDF GENERATOR — SAFE & PROFESSIONAL
# ======================================================
def generate_pdf_content():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    category  = request.args.get("category")
    period    = request.args.get("period")
    from_date = request.args.get("from_date")
    to_date   = request.args.get("to_date")

    where, params = build_where_conditions(category, period, from_date, to_date)

    cursor.execute(f"""
        SELECT item, SUM(amount) amount
        FROM income_expense
        WHERE category='Income' AND {' AND '.join(where)}
        GROUP BY item ORDER BY item
    """, params)
    incomes = cursor.fetchall()

    cursor.execute(f"""
        SELECT item, SUM(amount) amount
        FROM income_expense
        WHERE category='Expense' AND {' AND '.join(where)}
        GROUP BY item ORDER BY item
    """, params)
    expenses = cursor.fetchall()

    cursor.close()
    db.close()

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=50,
        rightMargin=50,
        topMargin=40,
        bottomMargin=50
    )

    styles = getSampleStyleSheet()

    header_style = ParagraphStyle(
        "Header",
        fontSize=18,
        alignment=1,
        fontName="Helvetica-Bold",
        textColor=colors.HexColor("#0B3C5D"),
        spaceAfter=10
    )

    section_style = ParagraphStyle(
        "Section",
        fontSize=13,
        fontName="Helvetica-Bold",
        textColor=colors.HexColor("#1F3A5F"),
        spaceBefore=15,
        spaceAfter=10,
        
    )

    income_style = ParagraphStyle(
        "Income",
        fontSize=11,
        textColor=colors.darkgreen,
        leftIndent=20,
        spaceAfter=4
    )

    expense_style = ParagraphStyle(
        "Expense",
        fontSize=11,
        textColor=colors.HexColor("#9B2C2C"),
        leftIndent=35,
        spaceAfter=3
    )

    total_style = ParagraphStyle(
        "Total",
        fontSize=12,
        fontName="Helvetica-Bold",
        spaceBefore=10
    )

    net_style = ParagraphStyle(
        "Net",
        fontSize=14,
        fontName="Helvetica-Bold",
        alignment=2,
        spaceBefore=25
    )

    footer_style = ParagraphStyle(
        "Footer",
        fontSize=8,
        alignment=1,
        textColor=colors.grey
    )

    story = []

    # LOGO
    logo_path = os.path.join("static", "img", "logo.jpg")
    if os.path.exists(logo_path):
        logo = Image(logo_path, 1.2 * inch, 1.2 * inch)
        logo.hAlign = "CENTER"
        story.extend([logo, Spacer(1, 12)])

    story.append(Paragraph("CASA CAUC", header_style))
    story.append(Paragraph(get_period_display(period, from_date, to_date), footer_style))

    # INCOME
    story.append(Paragraph("INCOME", section_style))
    total_income = 0

    for row in incomes:
        total_income += float(row["amount"])
        story.append(Paragraph(
            f"{row['item']} &nbsp;&nbsp;&nbsp;<b>GHS {row['amount']:,.2f}</b>",
            income_style
        ))

    story.append(Paragraph(
        f"TOTAL INCOME &nbsp;&nbsp;&nbsp;<b>GHS {total_income:,.2f}</b>",
        total_style
    ))

    # EXPENSES
    story.append(Paragraph("EXPENSES", section_style))
    total_expense = 0

    for row in expenses:
        total_expense += float(row["amount"])
        story.append(Paragraph(
            f"{row['item']} &nbsp;&nbsp;&nbsp;(GHS {row['amount']:,.2f})",
            expense_style
        ))

    story.append(Paragraph(
        f"TOTAL EXPENSES &nbsp;&nbsp;&nbsp;<b>(GHS {total_expense:,.2f})</b>",
        total_style
    ))

    # NET RESULT
    net = total_income - total_expense
    net_style.textColor = colors.darkgreen if net >= 0 else colors.darkred

    story.append(Paragraph(
        f"NET {'SURPLUS' if net >= 0 else 'DEFICIT'}: <b>GHS {net:,.2f}</b>",
        net_style
    ))

    # SIGNATURES
    story.append(Spacer(1, 35))
    signatures = Table([
        ["__________________", "__________________", "__________________"],
        ["Treasurer", "President", "Patron"]
    ], colWidths=[2.2 * inch] * 3)

    signatures.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('FONTSIZE', (0,1), (-1,1), 9),
        ('TOPPADDING', (0,0), (-1,0), 18),
    ]))

    story.append(signatures)
    story.append(Spacer(1, 20))
    story.append(Paragraph(
        f"Generated on {datetime.now().strftime('%d %B %Y at %I:%M %p')}",
        footer_style
    ))

    doc.build(story)
    buffer.seek(0)
    return buffer
