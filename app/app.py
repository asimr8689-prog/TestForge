"""
TestForge Demo Shop
--------------------
A deliberately small Flask application used as the system-under-test for the
TestForge Playwright/Pytest automation framework. It implements just enough
real behaviour (auth, catalog, cart, checkout) to exercise realistic UI
automation scenarios: form validation, navigation, search/filter, stateful
cart math, and a multi-step checkout flow.

State is kept in memory (module-level dicts) so the app needs no database.
A `/api/reset` endpoint lets the test suite put the app back into a known
state between test runs/sessions.
"""
from __future__ import annotations

import itertools
import re

from flask import Flask, redirect, render_template, request, session, url_for

app = Flask(__name__)
app.secret_key = "testforge-demo-secret-key-not-for-production"

# ---------------------------------------------------------------------------
# In-memory "database"
# ---------------------------------------------------------------------------

_PRODUCT_SEED = [
    {"id": 1, "name": "Wireless Mouse", "category": "Electronics", "price": 24.99, "stock": 15,
     "description": "Ergonomic wireless mouse with USB receiver."},
    {"id": 2, "name": "Mechanical Keyboard", "category": "Electronics", "price": 79.99, "stock": 8,
     "description": "Tactile mechanical keyboard with RGB backlight."},
    {"id": 3, "name": "USB-C Hub", "category": "Electronics", "price": 34.50, "stock": 20,
     "description": "7-in-1 USB-C hub with HDMI and card reader."},
    {"id": 4, "name": "Noise Cancelling Headphones", "category": "Audio", "price": 149.00, "stock": 5,
     "description": "Over-ear headphones with active noise cancellation."},
    {"id": 5, "name": "Bluetooth Speaker", "category": "Audio", "price": 45.00, "stock": 0,
     "description": "Portable speaker with 12-hour battery life."},
    {"id": 6, "name": "Standing Desk Mat", "category": "Office", "price": 29.99, "stock": 25,
     "description": "Anti-fatigue mat for standing desks."},
    {"id": 7, "name": "Desk Lamp", "category": "Office", "price": 19.95, "stock": 30,
     "description": "LED desk lamp with adjustable brightness."},
    {"id": 8, "name": "Notebook Stand", "category": "Office", "price": 22.00, "stock": 12,
     "description": "Aluminum laptop stand, adjustable height."},
]

_user_id_counter = itertools.count(1)


def _fresh_state():
    return {
        "products": [dict(p) for p in _PRODUCT_SEED],
        "users": {
            # seed account used by smoke tests
            "testuser": {"id": next(_user_id_counter), "email": "testuser@example.com",
                         "password": "Password123!"}
        },
    }


STATE = _fresh_state()

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def current_user():
    username = session.get("user")
    if username and username in STATE["users"]:
        return username
    return None


def get_cart() -> dict:
    return session.setdefault("cart", {})


def cart_items():
    cart = get_cart()
    items = []
    for pid_str, qty in cart.items():
        pid = int(pid_str)
        product = next((p for p in STATE["products"] if p["id"] == pid), None)
        if product:
            items.append({"product": product, "qty": qty, "subtotal": round(product["price"] * qty, 2)})
    return items


def cart_total():
    return round(sum(i["subtotal"] for i in cart_items()), 2)


def cart_count():
    return sum(get_cart().values())


@app.context_processor
def inject_globals():
    return {"current_user": current_user(), "cart_count": cart_count()}


# ---------------------------------------------------------------------------
# Routes - core pages
# ---------------------------------------------------------------------------

@app.route("/")
def home():
    return redirect(url_for("products"))


@app.route("/register", methods=["GET", "POST"])
def register():
    errors = {}
    values = {"username": "", "email": ""}
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        values["username"] = username
        values["email"] = email

        if len(username) < 3:
            errors["username"] = "Username must be at least 3 characters."
        elif username in STATE["users"]:
            errors["username"] = "That username is already taken."

        if not EMAIL_RE.match(email):
            errors["email"] = "Enter a valid email address."

        if len(password) < 8:
            errors["password"] = "Password must be at least 8 characters."

        if password != confirm:
            errors["confirm_password"] = "Passwords do not match."

        if not errors:
            STATE["users"][username] = {
                "id": next(_user_id_counter),
                "email": email,
                "password": password,
            }
            session["user"] = username
            return redirect(url_for("products"))

    return render_template("register.html", errors=errors, values=values)


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    username_value = ""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        username_value = username
        user = STATE["users"].get(username)
        if not user or user["password"] != password:
            error = "Invalid username or password."
        else:
            session["user"] = username
            next_url = request.args.get("next") or url_for("products")
            return redirect(next_url)
    return render_template("login.html", error=error, username_value=username_value)


@app.route("/logout")
def logout():
    session.pop("user", None)
    session.pop("cart", None)
    return redirect(url_for("products"))


@app.route("/products")
def products():
    query = request.args.get("q", "").strip().lower()
    category = request.args.get("category", "").strip()

    items = STATE["products"]
    if query:
        items = [p for p in items if query in p["name"].lower()]
    if category and category != "All":
        items = [p for p in items if p["category"] == category]

    categories = sorted({p["category"] for p in STATE["products"]})
    return render_template(
        "products.html",
        products=items,
        categories=categories,
        query=request.args.get("q", ""),
        selected_category=category or "All",
    )


@app.route("/product/<int:product_id>")
def product_detail(product_id):
    product = next((p for p in STATE["products"] if p["id"] == product_id), None)
    if not product:
        return render_template("not_found.html", kind="Product"), 404
    return render_template("product_detail.html", product=product)


# ---------------------------------------------------------------------------
# Cart
# ---------------------------------------------------------------------------

@app.route("/cart/add/<int:product_id>", methods=["POST"])
def cart_add(product_id):
    product = next((p for p in STATE["products"] if p["id"] == product_id), None)
    if not product:
        return redirect(url_for("products"))
    try:
        qty = max(1, int(request.form.get("quantity", 1)))
    except ValueError:
        qty = 1
    cart = get_cart()
    key = str(product_id)
    cart[key] = min(product["stock"], cart.get(key, 0) + qty) if product["stock"] else 0
    session.modified = True
    return redirect(request.referrer or url_for("products"))


@app.route("/cart/update/<int:product_id>", methods=["POST"])
def cart_update(product_id):
    cart = get_cart()
    key = str(product_id)
    try:
        qty = int(request.form.get("quantity", 1))
    except ValueError:
        qty = 1
    if qty <= 0:
        cart.pop(key, None)
    else:
        product = next((p for p in STATE["products"] if p["id"] == product_id), None)
        cap = product["stock"] if product else qty
        cart[key] = min(qty, cap) if cap else 0
    session.modified = True
    return redirect(url_for("cart_view"))


@app.route("/cart/remove/<int:product_id>", methods=["POST"])
def cart_remove(product_id):
    cart = get_cart()
    cart.pop(str(product_id), None)
    session.modified = True
    return redirect(url_for("cart_view"))


@app.route("/cart")
def cart_view():
    return render_template("cart.html", items=cart_items(), total=cart_total())


# ---------------------------------------------------------------------------
# Checkout
# ---------------------------------------------------------------------------

@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    if not current_user():
        return redirect(url_for("login", next=url_for("checkout")))

    items = cart_items()
    errors = {}
    values = {"full_name": "", "address": "", "city": "", "zip_code": "", "payment_method": "card"}

    if not items and request.method == "GET":
        return render_template("cart.html", items=items, total=0, empty_checkout=True)

    if request.method == "POST":
        for field in ("full_name", "address", "city", "zip_code"):
            values[field] = request.form.get(field, "").strip()
        values["payment_method"] = request.form.get("payment_method", "card")

        if len(values["full_name"]) < 2:
            errors["full_name"] = "Full name is required."
        if len(values["address"]) < 5:
            errors["address"] = "Address is required."
        if len(values["city"]) < 2:
            errors["city"] = "City is required."
        if not re.match(r"^\d{4,10}$", values["zip_code"]):
            errors["zip_code"] = "Enter a valid postal/ZIP code."
        if not items:
            errors["cart"] = "Your cart is empty."

        if not errors:
            order_id = f"ORD-{next(_user_id_counter):05d}"
            session["cart"] = {}
            session["last_order"] = order_id
            session["last_order_total"] = cart_total_from(items)
            return redirect(url_for("order_confirmation"))

    return render_template("checkout.html", items=items, total=cart_total(), errors=errors, values=values)


def cart_total_from(items):
    return round(sum(i["subtotal"] for i in items), 2)


@app.route("/order/confirmation")
def order_confirmation():
    order_id = session.get("last_order")
    if not order_id:
        return redirect(url_for("products"))
    total = session.get("last_order_total", 0)
    return render_template("confirmation.html", order_id=order_id, total=total)


# ---------------------------------------------------------------------------
# Test-support endpoint
# ---------------------------------------------------------------------------

@app.route("/api/reset", methods=["POST"])
def api_reset():
    """Resets in-memory state. Used by the test suite for isolation."""
    global STATE
    STATE = _fresh_state()
    session.clear()
    return {"status": "reset"}


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
