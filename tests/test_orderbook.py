from orderbook.orderbook import parse_orderbook,imbalance,microprice

def test_orderbook_math():
    bids,asks=parse_orderbook({'bids':[[99,5],[98,5]],'asks':[[101,10],[102,10]]})
    assert round(imbalance(bids,asks,1),4)==round((5-10)/15,4)
    assert microprice(bids,asks)>99 and microprice(bids,asks)<101
