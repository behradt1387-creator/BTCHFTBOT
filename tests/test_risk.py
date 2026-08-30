from config.settings import Settings
from risk.risk import RiskEngine

def test_risk_caps_exposure():
    cfg=Settings(mode='paper'); r=RiskEngine(cfg); d=r.check(15,100000,5,'LONG'); assert d.allowed and d.collateral <= 15*cfg.max_exposure_fraction+1e-9
