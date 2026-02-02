from db import init_db, get_connection
from order_book import match_orders
import random

init_db()

conn = get_connection()
cur = conn.cursor()

for _ in range(10):
    side = random.choice(["BUY", "SELL"])
    price = round(random.uniform(9, 12), 2)
    qty = random.randint(50, 200)

    cur.execute(
        "INSERT INTO orders (side, price, qty) VALUES (?, ?, ?)",
        (side, price, qty)
    )

conn.commit()
conn.close()

match_orders()

conn = get_connection()
cur = conn.cursor()

print("\nORDER BOOK")
print("BUY ORDERS:")
for row in cur.execute("SELECT price, qty FROM orders WHERE side='BUY' ORDER BY price DESC"):
    print(row)

print("\nSELL ORDERS:")
for row in cur.execute("SELECT price, qty FROM orders WHERE side='SELL' ORDER BY price ASC"):
    print(row)

print("\nTRADES:")
for row in cur.execute("SELECT price, qty FROM trades"):
    print(row)

conn.close()
