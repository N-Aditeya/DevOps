from flask import Flask, render_template, jsonify, request, session
from datetime import datetime
import os
import secrets

app = Flask(__name__, static_folder='static', template_folder='templates')

# NOTE: Replace this in production. It's needed for sessions.
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-change-me')

# Sample GIF catalog
GIFS = [
    {"id": 1, "name": "Dancing Cat", "price": 2.99, "url": "https://media.giphy.com/media/JIX9t2j0ZTN9S/giphy.gif"},
    {"id": 2, "name": "Happy Panda", "price": 3.49, "url": "https://media.giphy.com/media/3oriO0OEd9QIDdllqo/giphy.gif"},
    {"id": 3, "name": "Mind Blown", "price": 4.99, "url": "https://media.giphy.com/media/l46CkATpdyLwLI7vi/giphy.gif"},
    {"id": 4, "name": "Thumbs Up", "price": 1.99, "url": "https://media.giphy.com/media/l0K4k1O8l7JQ8iSVO/giphy.gif"},
    {"id": 5, "name": "LOL", "price": 2.49, "url": "https://media.giphy.com/media/5aLrlDiJPMPFS/giphy.gif"},
]

def _cart():
    return session.setdefault("cart", {})  # {gif_id: quantity}

@app.get("/")
def index():
    return render_template("index.html", gifs=GIFS)

@app.get("/cart")
def cart_page():
    return render_template("cart.html")

# --------- APIs ---------
@app.get("/api/gifs")
def api_gifs():
    return jsonify(GIFS)

@app.get("/api/cart")
def api_get_cart():
    """Returns a normalized cart payload with item details resolved."""
    cart = _cart()
    items = []
    total = 0.0
    gif_map = {g["id"]: g for g in GIFS}
    for sid, qty in cart.items():
        gid = int(sid)
        if gid in gif_map and qty > 0:
            g = gif_map[gid]
            line_total = round(qty * float(g["price"]), 2)
            total += line_total
            items.append({"id": g["id"], "name": g["name"], "price": g["price"], "qty": qty, "url": g["url"], "line_total": line_total})
    return jsonify({"items": items, "total": round(total, 2)})

@app.post("/api/cart/add")
def api_cart_add():
    payload = request.get_json(silent=True) or {}
    gid = str(payload.get("id"))
    qty = int(payload.get("qty", 1))
    if not gid.isdigit() or qty <= 0:
        return jsonify({"ok": False, "error": "Invalid id/qty"}), 400
    cart = _cart()
    cart[gid] = cart.get(gid, 0) + qty
    session["cart"] = cart
    return jsonify({"ok": True, "cart": cart})

@app.post("/api/cart/remove")
def api_cart_remove():
    payload = request.get_json(silent=True) or {}
    gid = str(payload.get("id"))
    cart = _cart()
    if gid in cart:
        cart.pop(gid)
        session["cart"] = cart
    return jsonify({"ok": True, "cart": cart})

@app.post("/api/checkout")
def api_checkout():
    """Simulates an order and clears the cart."""
    cart = _cart()
    if not cart:
        return jsonify({"ok": False, "error": "Cart is empty"}), 400
    order_id = secrets.token_hex(6)
    placed_at = datetime.utcnow().isoformat() + "Z"
    session["cart"] = {}
    return jsonify({"ok": True, "order_id": order_id, "placed_at": placed_at})

if __name__ == "__main__":
    # Run publicly on 0.0.0.0:5000 as requested
    app.run(host="0.0.0.0", port=5000, debug=True)
