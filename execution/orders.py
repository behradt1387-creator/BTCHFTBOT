from __future__ import annotations
from dataclasses import dataclass
@dataclass
class OrderIntent:
    side:str; trade_type:str; quantity:float; price:float|None; leverage:int; take_profit:float|None; stop_loss:float|None
