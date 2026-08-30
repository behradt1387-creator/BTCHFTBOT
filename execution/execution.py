from __future__ import annotations
import logging,time
from .orders import OrderIntent
log=logging.getLogger(__name__)
class ExecutionEngine:
    def __init__(self,cfg,exchange=None): self.cfg=cfg; self.exchange=exchange
    def open(self,intent:OrderIntent):
        payload={"symbol":self.cfg.symbol,"side":intent.side,"tradeType":intent.trade_type,"leverage":intent.leverage}
        if intent.trade_type=="LIMIT": payload["price"]=str(intent.price); payload["size"]=str(intent.quantity)
        else: payload["size"]=str(intent.quantity)
        if intent.take_profit is not None: payload["takeProfit"]=str(intent.take_profit)
        if intent.stop_loss is not None: payload["stopLoss"]=str(intent.stop_loss)
        started=time.perf_counter()
        if self.cfg.mode=="paper": return {"paper":True,"payload":payload,"latency_ms":0}
        if self.exchange is None: raise RuntimeError("Exchange not configured")
        return {"response":self.exchange.open_position(payload),"latency_ms":(time.perf_counter()-started)*1000}
