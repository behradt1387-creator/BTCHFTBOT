from __future__ import annotations
from dataclasses import dataclass
import math

@dataclass
class RiskDecision:
    allowed: bool
    quantity: float
    collateral: float
    leverage: int
    reason: str

class RiskEngine:
    def __init__(self,cfg): self.cfg=cfg; self.daily_loss=0.0; self.consecutive_losses=0; self.kill=False
    def update_trade(self,pnl):
        self.daily_loss += pnl
        self.consecutive_losses = self.consecutive_losses + 1 if pnl<0 else 0
        if self.daily_loss <= -self.cfg.max_daily_loss: self.kill=True
        if self.consecutive_losses>=self.cfg.max_consecutive_losses: self.kill=True
    def check(self,equity,mark,sl_bps,signal_side,market_max_leverage=None):
        if self.kill: return RiskDecision(False,0,0,1,"kill switch")
        if equity<=0 or mark<=0: return RiskDecision(False,0,0,1,"invalid equity/mark")
        risk_dollars=equity*self.cfg.risk_per_trade
        stop_frac=max(sl_bps/10000,1e-6)
        notional=risk_dollars/stop_frac
        max_notional=equity*self.cfg.max_exposure_fraction*max(1,self.cfg.max_leverage)
        notional=min(notional,max_notional)
        leverage=min(self.cfg.default_leverage, market_max_leverage or self.cfg.default_leverage, self.cfg.max_leverage)
        collateral=notional/leverage
        if collateral>equity*self.cfg.max_exposure_fraction:
            collateral=equity*self.cfg.max_exposure_fraction; notional=collateral*leverage
        qty=notional/mark
        return RiskDecision(qty>0,qty,collateral,leverage,"ok" if qty>0 else "zero qty")
