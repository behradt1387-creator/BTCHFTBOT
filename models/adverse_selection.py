from __future__ import annotations
class AdverseSelectionModel:
    def estimate(self, features):
        x=abs(float(features.get("micro_minus_mid_bps",0)))+abs(float(features.get("ret_0.5s_bps",0)))
        return max(0.0,min(1.0,x/20.0))
