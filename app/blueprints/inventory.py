from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required
from ..models import Product, StockMovement
from .. import db

inventory_bp = Blueprint("inventory", __name__, url_prefix="/inventory")


@inventory_bp.route("/")
@login_required
def list_movements():
    movements = StockMovement.query.order_by(StockMovement.created_at.desc()).limit(100).all()
    products = Product.query.order_by(Product.name).all()
    return render_template("inventory/list.html", movements=movements, products=products)


@inventory_bp.route("/adjust", methods=["POST"])
@login_required
def adjust_stock():
    product_id = int(request.form.get("product_id"))
    change = int(request.form.get("change"))
    reason = request.form.get("reason", "Manual adjustment")

    product = Product.query.get_or_404(product_id)
    product.quantity_on_hand += change

    movement = StockMovement(product_id=product.id, change=change, reason=reason)
    db.session.add(movement)
    db.session.commit()

    flash(f"Stock adjusted for {product.name}", "success")
    return redirect(url_for("inventory.list_movements"))
