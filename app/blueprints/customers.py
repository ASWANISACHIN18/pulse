from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required
from ..models import Customer
from .. import db

customers_bp = Blueprint("customers", __name__, url_prefix="/customers")


@customers_bp.route("/")
@login_required
def list_customers():
    status_filter = request.args.get("status")
    query = Customer.query
    if status_filter:
        query = query.filter_by(status=status_filter)
    customers = query.order_by(Customer.created_at.desc()).all()
    return render_template("customers/list.html", customers=customers, status_filter=status_filter)


@customers_bp.route("/new", methods=["GET", "POST"])
@login_required
def new_customer():
    if request.method == "POST":
        customer = Customer(
            name=request.form.get("name"),
            email=request.form.get("email"),
            phone=request.form.get("phone"),
            company=request.form.get("company"),
            status=request.form.get("status", "Lead"),
            notes=request.form.get("notes"),
        )
        db.session.add(customer)
        db.session.commit()
        flash("Customer added", "success")
        return redirect(url_for("customers.list_customers"))
    return render_template("customers/form.html", customer=None)


@customers_bp.route("/<int:customer_id>/edit", methods=["GET", "POST"])
@login_required
def edit_customer(customer_id):
    customer = Customer.query.get_or_404(customer_id)
    if request.method == "POST":
        customer.name = request.form.get("name")
        customer.email = request.form.get("email")
        customer.phone = request.form.get("phone")
        customer.company = request.form.get("company")
        customer.status = request.form.get("status")
        customer.notes = request.form.get("notes")
        db.session.commit()
        flash("Customer updated", "success")
        return redirect(url_for("customers.list_customers"))
    return render_template("customers/form.html", customer=customer)


@customers_bp.route("/<int:customer_id>/delete", methods=["POST"])
@login_required
def delete_customer(customer_id):
    customer = Customer.query.get_or_404(customer_id)
    db.session.delete(customer)
    db.session.commit()
    flash("Customer deleted", "success")
    return redirect(url_for("customers.list_customers"))
