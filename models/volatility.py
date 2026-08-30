from __future__ import annotations
import numpy as np
class VolatilityModel:
    """Small, transparent online volatility estimator; no future information."""
    def estimate(self, features): return max(float(features.get("realized_vol_1s",0.0)), 1e-8)
