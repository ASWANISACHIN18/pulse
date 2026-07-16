from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required
from ..models import Product
from .. import db

products_bp = Blueprint("products", __name__, url_prefix="/products")


@products_bp.route("/")
@login_required
def list_products():
    products = Product.query.order_by(Product.name).all()
    return render_template("products/list.html", products=products)


@products_bp.route("/new", methods=["GET", "POST"])
@login_required
def new_product():
    if request.method == "POST":
        product = Product(
            sku=request.form.get("sku"),
            name=request.form.get("name"),
            description=request.form.get("description"),
            unit_price=float(request.form.get("unit_price", 0)),
            quantity_on_hand=int(request.form.get("quantity_on_hand", 0)),
            reorder_level=int(request.form.get("reorder_level", 5)),
        )
        db.session.add(product)
        db.session.commit()
        flash("Product added", "success")
        return redirect(url_for("products.list_products"))
    return render_template("products/form.html", product=None)


@products_bp.route("/<int:product_id>/edit", methods=["GET", "POST"])
@login_required
def edit_product(product_id):
    product = Product.query.get_or_404(product_id)
    if request.method == "POST":
        product.sku = request.form.get("sku")
        product.name = request.form.get("name")
        product.description = request.form.get("description")
        product.unit_price = float(request.form.get("unit_price", 0))
        product.reorder_level = int(request.form.get("reorder_level", 5))
        db.session.commit()
        flash("Product updated", "success")
        return redirect(url_for("products.list_products"))
    return render_template("products/form.html", product=product)


@products_bp.route("/<int:product_id>/delete", methods=["POST"])
@login_required
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    flash("Product deleted", "success")
    return redirect(url_for("products.list_products"))
