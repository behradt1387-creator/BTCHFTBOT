from __future__ import annotations
from collections import deque
import math, statistics
from dataclasses import dataclass
from typing import Any
from orderbook.orderbook import parse_orderbook, mid, spread, imbalance, microprice

@dataclass
class FeatureState:
    mids: deque = None
    microprices: deque = None
    trades: deque = None
    last_bids: Any = None
    last_asks: Any = None
    def __post_init__(self):
        self.mids = self.mids or deque(maxlen=5000)
        self.microprices = self.microprices or deque(maxlen=5000)
        self.trades = self.trades or deque(maxlen=5000)

class FeatureEngine:
    def __init__(self): self.s=FeatureState()

    def update(self, ts_ms: int, orderbook_raw: dict, recent_trades=None) -> dict[str, float]:
        bids,asks=parse_orderbook(orderbook_raw)
        m=mid(bids,asks); sp=spread(bids,asks); mp=microprice(bids,asks)
        self.s.mids.append((ts_ms,m)); self.s.microprices.append((ts_ms,mp))
        if recent_trades:
            for t in self._normalize_trades(recent_trades): self.s.trades.append(t)
        feats={
            "mid":m,"spread":sp,"spread_bps":sp/m*10000 if m else 0,
            "microprice":mp,"micro_minus_mid_bps":(mp-m)/m*10000 if m else 0,
        }
        for L in (1,2,3,5,10,20): feats[f"obi_{L}"]=imbalance(bids,asks,L)
        feats["bid_depth_10"] = sum(x.size*x.price for x in bids[:10])
        feats["ask_depth_10"] = sum(x.size*x.price for x in asks[:10])
        feats["depth_quote"] = min(feats["bid_depth_10"], feats["ask_depth_10"])
        feats.update(self._returns(ts_ms,m))
        feats.update(self._trade_imbalance(ts_ms))
        feats["vol_regime"] = self._vol_regime()
        if self.s.last_bids is not None:
            feats["book_obi_delta_1"] = feats["obi_1"] - self._last_obi(self.s.last_bids,self.s.last_asks)
        else: feats["book_obi_delta_1"] = 0.0
        self.s.last_bids,self.s.last_asks=bids,asks
        return feats

    def _last_obi(self,bids,asks):
        bv=sum(x.size for x in bids[:1]); av=sum(x.size for x in asks[:1]); d=bv+av
        return (bv-av)/d if d else 0

    def _returns(self,ts,m):
        out={}
        for horizon in (0.1,0.25,0.5,1,2,5,10):
            target=ts-horizon*1000
            prev=min(self.s.mids, key=lambda z: abs(z[0]-target)) if self.s.mids else (ts,m)
            out[f"ret_{horizon:g}s_bps"]=(m/prev[1]-1)*10000 if prev[1] else 0
        vals=[]
        cutoff=ts-1000
        prev=None
        for t,p in self.s.mids:
            if t>=cutoff:
                if prev: vals.append(math.log(p/prev))
                prev=p
        rv=math.sqrt(sum(x*x for x in vals)) if vals else 0.0
        out["realized_vol_1s"]=rv
        return out

    def _trade_imbalance(self,ts):
        cutoff=ts-1000; buy=sell=0.0
        for t,side,qty in self.s.trades:
            if t>=cutoff:
                if side>0: buy+=qty
                else: sell+=qty
        total=buy+sell
        return {"trade_buy_qty_1s":buy,"trade_sell_qty_1s":sell,"trade_imbalance_1s":(buy-sell)/total if total else 0.0}

    def _vol_regime(self):
        rv=0.0
        if len(self.s.mids)>5:
            arr=[p for _,p in list(self.s.mids)[-50:]]
            rets=[math.log(arr[i]/arr[i-1]) for i in range(1,len(arr)) if arr[i-1]>0]
            rv=(sum(r*r for r in rets)/len(rets))**0.5 if rets else 0
        return 3 if rv>0.005 else 2 if rv>0.002 else 1 if rv>0.0005 else 0

    def _normalize_trades(self,raw):
        if isinstance(raw,dict): raw=raw.get("data") or raw.get("trades") or raw.get("result") or []
        out=[]
        for t in raw or []:
            if not isinstance(t,dict): continue
            ts=t.get("timestamp",t.get("time",t.get("createdAt")))
            if isinstance(ts,str):
                try: ts=int(float(ts))
                except: continue
            if ts and ts<10_000_000_000: ts*=1000
            side=str(t.get("side",t.get("takerSide",t.get("direction","")))).upper()
            q=t.get("size",t.get("quantity",t.get("qty",t.get("amount",0))))
            try:q=float(q)
            except:continue
            s=1 if side in {"BUY","LONG","B"} else -1
            out.append((int(ts or 0),s,q))
        return out
