from engine import OrderBook

def test_simple_match():
    ob = OrderBook()

    ob.add_order("BUY", 100, 10)
    ob.add_order("SELL", 100, 10)

    trades = ob.match()

    assert len(trades) == 1
    assert trades[0]["price"] == 100
    assert trades[0]["qty"] == 10

def test_partial_fill():
    ob = OrderBook()

    ob.add_order("BUY", 101, 15)
    ob.add_order("SELL", 101, 10)

    trades = ob.match()
    assert trades[0]["qty"] == 10
    assert ob.buys[0]["qty"] == 5
