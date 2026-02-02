from flask import Flask, render_template, request
from flask_socketio import SocketIO
from datetime import datetime
import random

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

# -----------------------------
# In-memory orders and trades
# -----------------------------
orders = {"BUY": [], "SELL": []}
trades = []

# -----------------------------
# Sorting function
# -----------------------------
def sort_orders():
    orders["BUY"].sort(key=lambda o: o["price"], reverse=True)  # highest first
    orders["SELL"].sort(key=lambda o: o["price"])               # lowest first

# -----------------------------
# Add random orders
# -----------------------------
def add_random_orders():
    # Random BUY < SELL
    buy_price = round(random.uniform(95, 104), 2)
    sell_price = round(random.uniform(buy_price + 0.5, 105), 2)
    buy_qty = random.randint(1, 10)
    sell_qty = random.randint(1, 10)

    orders["BUY"].append({"price": buy_price, "qty": buy_qty})
    orders["SELL"].append({"price": sell_price, "qty": sell_qty})

    # Random trade at midpoint
    trade_price = round((buy_price + sell_price) / 2, 2)
    trade_qty = random.randint(1, min(buy_qty, sell_qty))
    trades.append({"price": trade_price, "qty": trade_qty, "ts": datetime.now().timestamp()})

    sort_orders()
    socketio.emit("update_orders", {
        "buys": orders["BUY"][:10],
        "sells": orders["SELL"][:10],
        "trades": trades[-10:][::-1]  # newest trades first
    })

# -----------------------------
# Add manual order
# -----------------------------
def add_manual_order(side, price, qty):
    orders[side].append({"price": price, "qty": qty})
    sort_orders()
    socketio.emit("update_orders", {
        "buys": orders["BUY"][:10],
        "sells": orders["SELL"][:10],
        "trades": trades[-10:][::-1]
    })

# -----------------------------
# Template filter for timestamps
# -----------------------------
@app.template_filter('datetimeformat')
def datetimeformat(value):
    return datetime.fromtimestamp(value).strftime('%H:%M:%S')

# -----------------------------
# Routes
# -----------------------------
@app.route("/")
def index():
    return render_template("index.html", buys=orders["BUY"], sells=orders["SELL"], trades=trades)

@app.route("/generate")
def generate():
    add_random_orders()
    return "Orders generated!", 200

@app.route("/submit_order", methods=["POST"])
def submit_order():
    data = request.form
    add_manual_order(
        data.get("side", "BUY"),
        float(data.get("price", 0)),
        int(data.get("qty", 1))
    )
    return "Order submitted!", 200

# -----------------------------
# SocketIO events
# -----------------------------
@socketio.on("generate_random_orders")
def handle_generate():
    add_random_orders()

# -----------------------------
# Start server
# -----------------------------
if __name__ == "__main__":
    socketio.run(app, host="127.0.0.1", port=5000, debug=True)
