"""
Ranga Fast Food Centre - Main Flask Application
================================================
A full-stack food ordering web application.
Run: python app.py
"""

import os
import json
from datetime import datetime
from flask import (
    Flask, render_template, request, redirect,
    url_for, jsonify, session, flash
)
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename

# ─── App Configuration ───────────────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "ranga-fastfood-secret-2024")

# Database – SQLite for local, can swap to MySQL on Render
basedir = os.path.abspath(os.path.dirname(__file__))
app.config["SQLALCHEMY_DATABASE_URI"] = (
    os.environ.get("DATABASE_URL") or
    f"sqlite:///{os.path.join(basedir, 'ranga_fastfood.db')}"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# File uploads
UPLOAD_FOLDER = os.path.join(basedir, "static", "uploads")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

db = SQLAlchemy(app)

# ─── Menu ─────────────────────────────────────────────────────────────────────
MENU_ITEMS = [
    {"id": 1,  "name": "Gobi",        "price": 70, "emoji": "🥦", "category": "Veg",   "desc": "Crispy golden cauliflower tossed in spices"},
    {"id": 2,  "name": "Gobi Rice",   "price": 70, "emoji": "🍚", "category": "Veg",   "desc": "Fragrant rice with spiced cauliflower"},
    {"id": 3,  "name": "RGG Rice",    "price": 70, "emoji": "🍛", "category": "Veg",   "desc": "Signature house special rice dish"},
    {"id": 4,  "name": "Egg Noodles", "price": 70, "emoji": "🍜", "category": "Egg",   "desc": "Wok-tossed noodles with fresh eggs"},
    {"id": 5,  "name": "Noodles",     "price": 70, "emoji": "🍝", "category": "Veg",   "desc": "Classic stir-fried noodles with veggies"},
    {"id": 6,  "name": "Tomato Rice", "price": 70, "emoji": "🍅", "category": "Veg",   "desc": "Tangy tomato rice with aromatic spices"},
    {"id": 7,  "name": "Jeera Rice",  "price": 70, "emoji": "🌾", "category": "Veg",   "desc": "Fluffy cumin-scented basmati rice"},
    {"id": 8,  "name": "Omelettes",   "price": 70, "emoji": "🍳", "category": "Egg",   "desc": "Fluffy masala omelette, made to order"},
    {"id": 9,  "name": "Egg Gobi",    "price": 70, "emoji": "🥚", "category": "Egg",   "desc": "Egg and cauliflower stir-fry delight"},
]

# ─── Models ───────────────────────────────────────────────────────────────────
class Customer(db.Model):
    __tablename__ = "customers"
    id         = db.Column(db.Integer, primary_key=True)
    name       = db.Column(db.String(100), nullable=False)
    phone      = db.Column(db.String(20),  nullable=False)
    address    = db.Column(db.Text)
    email      = db.Column(db.String(120))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    orders     = db.relationship("Order", backref="customer", lazy=True)


class Order(db.Model):
    __tablename__ = "orders"
    id           = db.Column(db.Integer, primary_key=True)
    customer_id  = db.Column(db.Integer, db.ForeignKey("customers.id"), nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    status       = db.Column(db.String(20), default="pending")
    notes        = db.Column(db.Text)
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)
    items        = db.relationship("OrderItem", backref="order", lazy=True)
    payment      = db.relationship("Payment", backref="order", uselist=False)


class OrderItem(db.Model):
    __tablename__ = "order_items"
    id         = db.Column(db.Integer, primary_key=True)
    order_id   = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False)
    item_name  = db.Column(db.String(100), nullable=False)
    item_price = db.Column(db.Float, nullable=False)
    quantity   = db.Column(db.Integer, nullable=False)
    subtotal   = db.Column(db.Float, nullable=False)


class Payment(db.Model):
    __tablename__ = "payments"
    id                  = db.Column(db.Integer, primary_key=True)
    order_id            = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False)
    payment_method      = db.Column(db.String(50), default="PhonePe")
    screenshot_filename = db.Column(db.String(200))
    transaction_id      = db.Column(db.String(100))
    status              = db.Column(db.String(20), default="pending")
    created_at          = db.Column(db.DateTime, default=datetime.utcnow)


# ─── Helpers ──────────────────────────────────────────────────────────────────
def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def get_cart():
    return session.get("cart", [])


def save_cart(cart):
    session["cart"] = cart
    session.modified = True


# ─── Public Routes ────────────────────────────────────────────────────────────
@app.route("/")
def home():
    return render_template("home.html", menu_items=MENU_ITEMS[:6])


@app.route("/menu")
def menu():
    category = request.args.get("category", "All")
    if category == "All":
        items = MENU_ITEMS
    else:
        items = [i for i in MENU_ITEMS if i["category"] == category]
    return render_template("menu.html", menu_items=items, active_cat=category)


@app.route("/cart")
def cart():
    cart_items = get_cart()
    total = sum(i["price"] * i["qty"] for i in cart_items)
    return render_template("cart.html", cart_items=cart_items, total=total)


@app.route("/checkout")
def checkout():
    cart_items = get_cart()
    if not cart_items:
        flash("Your cart is empty!", "warning")
        return redirect(url_for("menu"))
    total = sum(i["price"] * i["qty"] for i in cart_items)
    return render_template("checkout.html", cart_items=cart_items, total=total)


@app.route("/payment/<int:order_id>")
def payment(order_id):
    order = Order.query.get_or_404(order_id)
    return render_template("payment.html", order=order)


@app.route("/success/<int:order_id>")
def success(order_id):
    order = Order.query.get_or_404(order_id)
    return render_template("success.html", order=order)


# ─── Cart API ─────────────────────────────────────────────────────────────────
@app.route("/api/cart/add", methods=["POST"])
def api_add_to_cart():
    data    = request.get_json()
    item_id = int(data.get("id", 0))
    item    = next((i for i in MENU_ITEMS if i["id"] == item_id), None)
    if not item:
        return jsonify({"success": False, "message": "Item not found"}), 404

    cart = get_cart()
    existing = next((c for c in cart if c["id"] == item_id), None)
    if existing:
        existing["qty"] += 1
    else:
        cart.append({"id": item["id"], "name": item["name"],
                     "price": item["price"], "emoji": item["emoji"], "qty": 1})
    save_cart(cart)
    total_items = sum(c["qty"] for c in cart)
    return jsonify({"success": True, "cart_count": total_items, "message": f"{item['name']} added!"})


@app.route("/api/cart/update", methods=["POST"])
def api_update_cart():
    data    = request.get_json()
    item_id = int(data.get("id", 0))
    action  = data.get("action")  # "inc" | "dec" | "remove"
    cart    = get_cart()

    for item in cart:
        if item["id"] == item_id:
            if action == "inc":
                item["qty"] += 1
            elif action == "dec":
                item["qty"] = max(0, item["qty"] - 1)
            elif action == "remove":
                item["qty"] = 0
            break

    cart = [i for i in cart if i["qty"] > 0]
    save_cart(cart)
    total      = sum(i["price"] * i["qty"] for i in cart)
    total_items = sum(i["qty"] for i in cart)
    return jsonify({"success": True, "cart": cart, "total": total, "cart_count": total_items})


@app.route("/api/cart/clear", methods=["POST"])
def api_clear_cart():
    save_cart([])
    return jsonify({"success": True})


@app.route("/api/cart/count")
def api_cart_count():
    cart  = get_cart()
    count = sum(i["qty"] for i in cart)
    return jsonify({"count": count})


# ─── Order Placement ──────────────────────────────────────────────────────────
@app.route("/place_order", methods=["POST"])
def place_order():
    cart_items = get_cart()
    if not cart_items:
        flash("Cart is empty!", "warning")
        return redirect(url_for("menu"))

    name    = request.form.get("name", "").strip()
    phone   = request.form.get("phone", "").strip()
    address = request.form.get("address", "").strip()
    email   = request.form.get("email", "").strip()
    notes   = request.form.get("notes", "").strip()

    if not name or not phone:
        flash("Name and Phone are required.", "danger")
        return redirect(url_for("checkout"))

    # Save customer
    customer = Customer(name=name, phone=phone, address=address, email=email)
    db.session.add(customer)
    db.session.flush()

    total = sum(i["price"] * i["qty"] for i in cart_items)
    order = Order(customer_id=customer.id, total_amount=total, notes=notes)
    db.session.add(order)
    db.session.flush()

    for ci in cart_items:
        oi = OrderItem(
            order_id=order.id,
            item_name=ci["name"],
            item_price=ci["price"],
            quantity=ci["qty"],
            subtotal=ci["price"] * ci["qty"]
        )
        db.session.add(oi)

    db.session.commit()
    save_cart([])  # clear cart
    return redirect(url_for("payment", order_id=order.id))


# ─── Payment Upload ───────────────────────────────────────────────────────────
@app.route("/upload_payment/<int:order_id>", methods=["POST"])
def upload_payment(order_id):
    order = Order.query.get_or_404(order_id)
    txn_id = request.form.get("transaction_id", "").strip()
    file   = request.files.get("screenshot")
    filename = None

    if file and allowed_file(file.filename):
        filename = secure_filename(f"order_{order_id}_{file.filename}")
        file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

    pay = Payment(
        order_id=order_id,
        transaction_id=txn_id,
        screenshot_filename=filename,
        status="pending"
    )
    db.session.add(pay)
    order.status = "confirmed"
    db.session.commit()
    return redirect(url_for("success", order_id=order_id))


# ─── Admin Routes ─────────────────────────────────────────────────────────────
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "ranga@admin2024")

@app.route("/admin", methods=["GET", "POST"])
def admin_login():
    if session.get("admin_logged_in"):
        return redirect(url_for("admin_dashboard"))
    if request.method == "POST":
        pwd = request.form.get("password", "")
        if pwd == ADMIN_PASSWORD:
            session["admin_logged_in"] = True
            return redirect(url_for("admin_dashboard"))
        flash("Wrong password!", "danger")
    return render_template("admin_login.html")


@app.route("/admin/dashboard")
def admin_dashboard():
    if not session.get("admin_logged_in"):
        return redirect(url_for("admin_login"))
    search = request.args.get("search", "").strip()
    status_filter = request.args.get("status", "")

    query = Order.query.order_by(Order.created_at.desc())
    if status_filter:
        query = query.filter(Order.status == status_filter)
    if search:
        query = query.join(Customer).filter(
            (Customer.name.ilike(f"%{search}%")) |
            (Customer.phone.ilike(f"%{search}%"))
        )
    orders = query.all()
    stats = {
        "total_orders"  : Order.query.count(),
        "total_revenue" : db.session.query(db.func.sum(Order.total_amount)).scalar() or 0,
        "pending"       : Order.query.filter_by(status="pending").count(),
        "confirmed"     : Order.query.filter_by(status="confirmed").count(),
    }
    return render_template("admin_dashboard.html", orders=orders, stats=stats,
                           search=search, status_filter=status_filter)


@app.route("/admin/order/<int:order_id>")
def admin_order_detail(order_id):
    if not session.get("admin_logged_in"):
        return redirect(url_for("admin_login"))
    order = Order.query.get_or_404(order_id)
    return render_template("admin_order_detail.html", order=order)


@app.route("/admin/update_status/<int:order_id>", methods=["POST"])
def admin_update_status(order_id):
    if not session.get("admin_logged_in"):
        return jsonify({"success": False}), 403
    order = Order.query.get_or_404(order_id)
    order.status = request.form.get("status", order.status)
    if order.payment:
        order.payment.status = request.form.get("payment_status", order.payment.status)
    db.session.commit()
    flash("Order updated!", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin_logged_in", None)
    return redirect(url_for("home"))


# ─── Init DB & Run ────────────────────────────────────────────────────────────
with app.app_context():
    db.create_all()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=True, host="0.0.0.0", port=port)
