# engine.py
import time



class OrderBook:
    def __init__(self):
        self.buys = []    # list of dicts: {"price", "qty", "ts"}
        self.sells = []
        self.trades = []
    # ---------- ADD THIS ----------


def trades_to_candles(trades, interval_sec=60):
    """
    Convert raw trades → OHLC candles
    interval_sec = 60  -> 1 minute candles
    """

    buckets = defaultdict(list)

    for t in trades:
        bucket = math.floor(t["ts"] / interval_sec) * interval_sec
        buckets[bucket].append(t["price"])

    candles = []

    for ts in sorted(buckets.keys()):
        prices = buckets[ts]

        candles.append({
            "t": ts,
            "o": prices[0],
            "h": max(prices),
            "l": min(prices),
            "c": prices[-1]
        })

    return candles


    def add_order(self, side, price, qty):
        order = {"side": side, "price": price, "qty": qty, "ts": time.time()}
        if side == "BUY":
            self.buys.append(order)
        else:
            self.sells.append(order)

    def match(self):
        trades = []
        # Sort by price-time priority
        self.buys.sort(key=lambda o: (-o["price"], o["ts"]))
        self.sells.sort(key=lambda o: (o["price"], o["ts"]))

        while self.buys and self.sells and self.buys[0]["price"] >= self.sells[0]["price"]:
            buy = self.buys[0]
            sell = self.sells[0]
            trade_qty = min(buy["qty"], sell["qty"])
            trade_price = sell["price"]

            trades.append({"price": trade_price, "qty": trade_qty, "ts": time.time()})

            buy["qty"] -= trade_qty
            sell["qty"] -= trade_qty

            if buy["qty"] == 0:
                self.buys.pop(0)
            if sell["qty"] == 0:
                self.sells.pop(0)

        self.trades.extend(trades)
        return trades
