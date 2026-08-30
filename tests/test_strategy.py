from config.settings import Settings
from strategy.strategy import MicrostructureStrategy

def test_strategy_does_not_trade_wide_spread():
    cfg=Settings(mode='paper'); s=MicrostructureStrategy(cfg)
    f={'spread_bps':50,'depth_quote':1000,'realized_vol_1s':0,'obi_5':1,'obi_1':1,'trade_imbalance_1s':1,'micro_minus_mid_bps':1,'ret_1s_bps':1}
    assert s.decide(f) is None
