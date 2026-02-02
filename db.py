# db.py
import sqlite3

DB_FILE = "orders.db"

def get_connection():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    return conn

def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # Orders table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        side TEXT,
        price REAL,
        qty INTEGER,
        ts REAL
    )
    """)

    # Trades table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS trades (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        price REAL,
        qty INTEGER,
        ts REAL
    )
    """)
    conn.commit()
    conn.close()
