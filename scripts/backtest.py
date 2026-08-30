from __future__ import annotations
import argparse,json,pandas as pd
from config.settings import Settings
from strategy.strategy import MicrostructureStrategy
from backtest.engine import EventBacktester
from backtest.metrics import metrics
from backtest.monte_carlo import simulate_trade_bootstrap

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('features_csv'); ap.add_argument('--initial',type=float,default=15); args=ap.parse_args()
    cfg=Settings(mode='backtest'); df=pd.read_csv(args.features_csv); events=[{'ts_ms':int(r.ts_ms),'features':r._asdict() if hasattr(r,'_asdict') else dict(r)} for _,r in df.iterrows()]
    r=EventBacktester(cfg,MicrostructureStrategy(cfg)).run(events,args.initial); m=metrics(r.trades,r.equity_curve); print(json.dumps(m,indent=2,default=str))
    if len(r.trades): print(json.dumps(simulate_trade_bootstrap(r.trades.pnl.values/args.initial,n=10000),indent=2,default=str))
if __name__=='__main__': main()
