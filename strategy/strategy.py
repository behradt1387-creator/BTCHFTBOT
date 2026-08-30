from __future__ import annotations
from dataclasses import dataclass
from models.direction import DirectionModel
from models.volatility import VolatilityModel
from models.fill_probability import FillProbabilityModel
from models.adverse_selection import AdverseSelectionModel

@dataclass
class Signal:
    side: str
    probability: float
    tp_bps: float
    sl_bps: float
    net_edge_bps: float
    reason: str
    passive: bool

class MicrostructureStrategy:
    """Evidence-first baseline. It is intentionally conservative and requires a trained model for high-confidence mode."""
    def __init__(self, cfg, direction=None):
        self.cfg=cfg
        self.direction=direction
        self.vol=VolatilityModel(); self.fill=FillProbabilityModel(); self.adv=AdverseSelectionModel()

    def decide(self, f:dict)->Signal|None:
        if f.get("spread_bps",99)>self.cfg.max_spread_bps: return None
        if f.get("depth_quote",0)<self.cfg.min_depth_quote: return None
        if f.get("realized_vol_1s",0)>self.cfg.max_realized_vol_1s: return None
        p=self.direction.predict_proba(f) if self.direction else self._baseline_probability(f)
        side="LONG" if p>=0.5 else "SHORT"
        confidence=max(p,1-p)
        if confidence<self.cfg.min_signal_probability: return None
        vol=self.vol.estimate(f)
        tp=max(2.0, min(12.0, vol*10000*2.0))
        sl=max(1.5, min(8.0, vol*10000*1.25))
        gross=confidence*(tp+sl)-sl
        fee_bps=self.cfg.taker_fee_rate*10000*2
        slippage=self.cfg.assumed_slippage_bps*2
        adverse=self.adv.estimate(f)*max(1.0,sl)
        fillp=self.fill.estimate(f,passive=True)
        net=gross-fee_bps-slippage-adverse
        passive=(fillp>0.6 and abs(f.get("micro_minus_mid_bps",0))<max(2.0,f.get("spread_bps",1)))
        if net<self.cfg.min_net_edge_bps: return None
        return Signal(side,confidence,tp,sl,net,"microprice+OBI+trade-flow",passive)

    def _baseline_probability(self,f):
        # Research placeholder used only until a strictly OOS-trained direction model exists.
        z=1.8*f.get("obi_5",0)+0.9*f.get("trade_imbalance_1s",0)+0.12*f.get("micro_minus_mid_bps",0)+0.04*f.get("ret_1s_bps",0)-0.03*f.get("spread_bps",0)
        import math
        return 1/(1+math.exp(-z))
