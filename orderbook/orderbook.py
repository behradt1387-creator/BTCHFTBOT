from __future__ import annotations
from dataclasses import dataclass
from typing import Iterable

@dataclass(frozen=True)
class Level:
    price: float
    size: float

def _levels(raw, side: str) -> list[Level]:
    if isinstance(raw, dict):
        raw = raw.get(side) or raw.get(side.lower()) or raw.get(side.capitalize()) or []
    out=[]
    for x in raw or []:
        if isinstance(x, dict):
            p=x.get("price", x.get("p")); q=x.get("size", x.get("quantity", x.get("qty", x.get("q"))))
        else:
            p,q=x[0],x[1]
        out.append(Level(float(p), float(q)))
    return out

def parse_orderbook(raw: dict) -> tuple[list[Level], list[Level]]:
    bids = sorted(_levels(raw, "bids"), key=lambda x: x.price, reverse=True)
    asks = sorted(_levels(raw, "asks"), key=lambda x: x.price)
    if not bids or not asks:
        raise ValueError("Order book missing bids or asks")
    return bids, asks

def mid(bids, asks): return (bids[0].price + asks[0].price) / 2.0

def spread(bids, asks): return asks[0].price - bids[0].price

def imbalance(bids, asks, levels=5, power=0.0):
    b=bids[:levels]; a=asks[:levels]
    if power == 0:
        bv=sum(x.size for x in b); av=sum(x.size for x in a)
    else:
        m=(b[0].price+a[0].price)/2
        bv=sum(x.size/(1+abs(m-x.price)/m*10_000)**power for x in b)
        av=sum(x.size/(1+abs(x.price-m)/m*10_000)**power for x in a)
    d=bv+av
    return (bv-av)/d if d else 0.0

def microprice(bids, asks):
    bid,ask=bids[0],asks[0]
    total=bid.size+ask.size
    if total <= 0: return (bid.price+ask.price)/2
    return (ask.price*bid.size + bid.price*ask.size)/total
