from __future__ import annotations
class FillProbabilityModel:
    def estimate(self, features, passive=True):
        obi=float(features.get("obi_1",0)); spread=float(features.get("spread_bps",99)); depth=float(features.get("depth_quote",0))
        if not passive: return 1.0
        # Heuristic prior, explicitly not a trained empirical model.
        score=0.5 + 0.2*abs(obi) - 0.02*max(spread-1,0) + 0.05*min(depth/100,1)
        return max(0.02,min(0.98,score))
