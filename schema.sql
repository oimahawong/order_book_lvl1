/* This schema models a simplified limit order book */
CREATE TABLE orders (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  symbol TEXT NOT NULL,
  side TEXT CHECK(side IN ('BUY','SELL')),
  price REAL NOT NULL,
  quantity INTEGER NOT NULL,
  timestamp REAL NOT NULL
);
