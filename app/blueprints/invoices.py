import random
import string
from datetime import datetime, timedelta
from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required
from ..models import Invoice, InvoiceItem, Customer, Product, StockMovement
from .. import db

invoices_bp = Blueprint("invoices", __name__, url_prefix="/invoices")


def generate_invoice_number():
    suffix = "".join(random.choices(string.digits, k=5))
    return f"INV-{datetime.utcnow().strftime('%Y%m')}-{suffix}"


@invoices_bp.route("/")
@login_required
def list_invoices():
    invoices = Invoice.query.order_by(Invoice.created_at.desc()).all()
    return render_template("invoices/list.html", invoices=invoices)


@invoices_bp.route("/new", methods=["GET", "POST"])
@login_required
def new_invoice():
    if request.method == "POST":
        customer_id = int(request.form.get("customer_id"))
        due_days = int(request.form.get("due_days", 14))

        invoice = Invoice(
            invoice_number=generate_invoice_number(),
            customer_id=customer_id,
            status="Draft",
            issue_date=datetime.utcnow().date(),
            due_date=datetime.utcnow().date() + timedelta(days=due_days),
        )
        db.session.add(invoice)
        db.session.flush()  # get invoice.id before commit

        product_ids = request.form.getlist("product_id")
        quantities = request.form.getlist("quantity")

        for pid, qty in zip(product_ids, quantities):
            if not pid or not qty:
                continue
            product = Product.query.get(int(pid))
            item = InvoiceItem(
                invoice_id=invoice.id,
                product_id=product.id,
                quantity=int(qty),
                unit_price=product.unit_price,
            )
            db.session.add(item)

        db.session.commit()
        flash("Invoice created", "success")
        return redirect(url_for("invoices.view_invoice", invoice_id=invoice.id))

    customers = Customer.query.order_by(Customer.name).all()
    products = Product.query.order_by(Product.name).all()
    return render_template("invoices/form.html", customers=customers, products=products)


@invoices_bp.route("/<int:invoice_id>")
@login_required
def view_invoice(invoice_id):
    invoice = Invoice.query.get_or_404(invoice_id)
    return render_template("invoices/view.html", invoice=invoice)


@invoices_bp.route("/<int:invoice_id>/status", methods=["POST"])
@login_required
def update_status(invoice_id):
    invoice = Invoice.query.get_or_404(invoice_id)
    new_status = request.form.get("status")

    # When marking as Sent for the first time, deduct stock
    if new_status == "Sent" and invoice.status == "Draft":
        for item in invoice.items:
            item.product.quantity_on_hand -= item.quantity
            movement = StockMovement(
                product_id=item.product_id,
                change=-item.quantity,
                reason=f"Invoice {invoice.invoice_number}",
            )
            db.session.add(movement)

    invoice.status = new_status
    db.session.commit()
    flash(f"Invoice marked as {new_status}", "success")
    return redirect(url_for("invoices.view_invoice", invoice_id=invoice.id))


@invoices_bp.route("/<int:invoice_id>/delete", methods=["POST"])
@login_required
def delete_invoice(invoice_id):
    invoice = Invoice.query.get_or_404(invoice_id)
    db.session.delete(invoice)
    db.session.commit()
    flash("Invoice deleted", "success")
    return redirect(url_for("invoices.list_invoices"))
