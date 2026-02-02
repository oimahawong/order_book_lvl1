import time
from db import get_connection

def get_best_bid():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, price, qty FROM orders
        WHERE side = 'BUY'
        ORDER BY price DESC
        LIMIT 1
    """)
    row = cur.fetchone()
    conn.close()
    return row

def get_best_ask():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, price, qty FROM orders
        WHERE side = 'SELL'
        ORDER BY price ASC
        LIMIT 1
    """)
    row = cur.fetchone()
    conn.close()
    return row
def match_orders():
    conn = get_connection()
    cur = conn.cursor()

    while True:
        bid = get_best_bid()
        ask = get_best_ask()

        if not bid or not ask:
            break

        bid_id, bid_price, bid_qty = bid
        ask_id, ask_price, ask_qty = ask

        if bid_price < ask_price:
            break

        trade_qty = min(bid_qty, ask_qty)
        trade_price = ask_price

        cur.execute("""
            INSERT INTO trades (buy_order_id, sell_order_id, price, qty, ts)
            VALUES (?, ?, ?, ?, ?)
        """, (bid_id, ask_id, trade_price, trade_qty, time.time()))

        cur.execute("UPDATE orders SET qty = qty - ? WHERE id = ?", (trade_qty, bid_id))
        cur.execute("UPDATE orders SET qty = qty - ? WHERE id = ?", (trade_qty, ask_id))
        cur.execute("DELETE FROM orders WHERE qty = 0")

        conn.commit()

    conn.close()
