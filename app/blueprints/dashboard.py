from flask import Blueprint, render_template
from flask_login import login_required
from ..models import Customer, Product, Invoice
from datetime import datetime, timedelta
from .. import db

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/")


@dashboard_bp.route("/")
@login_required
def index():
    total_customers = Customer.query.count()
    total_products = Product.query.count()
    total_invoices = Invoice.query.count()

    low_stock_products = Product.query.filter(
        Product.quantity_on_hand <= Product.reorder_level
    ).all()

    recent_invoices = Invoice.query.order_by(Invoice.created_at.desc()).limit(5).all()

    all_invoices = Invoice.query.all()
    total_revenue = sum(inv.total for inv in all_invoices if inv.status == "Paid")

    # Build a 6-month revenue trend (Paid invoices only) for the dashboard chart
    today = datetime.utcnow().date()
    labels = []
    revenue_series = []
    cursor = today.replace(day=1)
    month_points = []
    for i in range(5, -1, -1):
        year = cursor.year
        month = cursor.month - i
        while month <= 0:
            month += 12
            year -= 1
        month_points.append((year, month))

    for (year, month) in month_points:
        label = datetime(year, month, 1).strftime("%b")
        labels.append(label)
        total = sum(
            inv.total
            for inv in all_invoices
            if inv.status == "Paid" and inv.issue_date and inv.issue_date.year == year and inv.issue_date.month == month
        )
        revenue_series.append(round(total, 2))

    status_counts = {"Draft": 0, "Sent": 0, "Paid": 0, "Overdue": 0}
    for inv in all_invoices:
        if inv.status in status_counts:
            status_counts[inv.status] += 1

    return render_template(
        "dashboard/index.html",
        total_customers=total_customers,
        total_products=total_products,
        total_invoices=total_invoices,
        low_stock_products=low_stock_products,
        recent_invoices=recent_invoices,
        total_revenue=total_revenue,
        chart_labels=labels,
        chart_revenue=revenue_series,
        status_labels=list(status_counts.keys()),
        status_values=list(status_counts.values()),
    )
