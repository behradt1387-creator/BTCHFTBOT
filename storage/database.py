from __future__ import annotations
import json, sqlite3, threading
from pathlib import Path
class Database:
    def __init__(self,path):
        Path(path).parent.mkdir(parents=True,exist_ok=True); self.con=sqlite3.connect(path,check_same_thread=False); self.lock=threading.Lock(); self.init()
    def init(self):
        sql='''CREATE TABLE IF NOT EXISTS events(ts_ms INTEGER, kind TEXT, symbol TEXT, payload TEXT);
        CREATE TABLE IF NOT EXISTS trades(id INTEGER PRIMARY KEY AUTOINCREMENT, ts_ms INTEGER, symbol TEXT, side TEXT, entry REAL, exit REAL, qty REAL, leverage INTEGER, order_type TEXT, maker INTEGER, spread_bps REAL, model_prob REAL, ev_bps REAL, pnl REAL, fees REAL, slippage REAL, holding_ms INTEGER, entry_reason TEXT, exit_reason TEXT, latency_ms REAL);
        CREATE TABLE IF NOT EXISTS predictions(ts_ms INTEGER, model TEXT, probability REAL, expected_return REAL, payload TEXT);
        CREATE TABLE IF NOT EXISTS errors(ts_ms INTEGER, component TEXT, message TEXT);
        '''
        with self.lock:self.con.executescript(sql); self.con.commit()
    def log_event(self,ts_ms,kind,symbol,payload):
        with self.lock:self.con.execute('INSERT INTO events VALUES(?,?,?,?)',(ts_ms,kind,symbol,json.dumps(payload))); self.con.commit()
    def log_error(self,component,message,ts_ms):
        with self.lock:self.con.execute('INSERT INTO errors VALUES(?,?,?)',(ts_ms,component,message)); self.con.commit()
    def close(self): self.con.close()
