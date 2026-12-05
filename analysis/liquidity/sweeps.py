"""Detect wick-through and same-candle close-reclaim liquidity sweeps."""
from dataclasses import dataclass
from collections.abc import Sequence
from core.contracts import Candle
from analysis.liquidity.equal_levels import EqualLevel
from analysis.swings.pivots import PivotKind

@dataclass(frozen=True,slots=True)
class LiquiditySweep:
    index:int
    timestamp:object
    direction:str
    level:float
    extreme:float
    overshoot:float
    reference:EqualLevel

def detect_liquidity_sweeps(candles:Sequence[Candle],levels:Sequence[EqualLevel])->tuple[LiquiditySweep,...]:
    if any(not isinstance(c,Candle) for c in candles) or any(not isinstance(x,EqualLevel) for x in levels): raise TypeError("invalid input")
    out=[]
    for i,c in enumerate(candles):
        for x in levels:
            if x.kind is PivotKind.HIGH and c.high>x.price and c.close<x.price:
                out.append(LiquiditySweep(i,c.timestamp,"buy_side",x.price,c.high,c.high-x.price,x))
            elif x.kind is PivotKind.LOW and c.low<x.price and c.close>x.price:
                out.append(LiquiditySweep(i,c.timestamp,"sell_side",x.price,c.low,x.price-c.low,x))
    return tuple(out)
