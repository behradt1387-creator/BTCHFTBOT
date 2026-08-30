from __future__ import annotations
import signal,logging,time
from config.settings import Settings
from exchange.truetrade import TrueTradeAdapter
from data.market_data import RESTMarketData
from features.features import FeatureEngine
from strategy.strategy import MicrostructureStrategy
from storage.database import Database
logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(name)s %(message)s')
stop=False
def main():
    global stop; cfg=Settings(mode='paper'); cfg.validate(); ex=TrueTradeAdapter(cfg.api_key,cfg.api_secret,cfg.rest_base_url,cfg.request_timeout_s); db=Database(cfg.db_path); fe=FeatureEngine(); strat=MicrostructureStrategy(cfg)
    def handler(s):
        f=fe.update(s['ts_ms'],s['orderbook'],s['trades']); db.log_event(s['ts_ms'],'features',cfg.symbol,f); sig=strat.decide(f)
        logging.info('mid=%.2f spread=%.2fbps obi5=%.3f p=%s signal=%s',f['mid'],f['spread_bps'],f['obi_5'],None if sig is None else round(sig.probability,4),None if sig is None else sig.side)
    for sig in (signal.SIGINT,signal.SIGTERM): signal.signal(sig,lambda *_:globals().__setitem__('stop',True))
    RESTMarketData(ex,cfg.symbol,db,cfg.market_poll_interval_s).run(handler,lambda:stop)
if __name__=='__main__': main()
