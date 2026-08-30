from __future__ import annotations
class KillSwitch:
    def __init__(self): self.active=False; self.reason=""
    def trigger(self,reason): self.active=True; self.reason=reason
    def reset(self): self.active=False; self.reason=""
    def check(self): return not self.active
