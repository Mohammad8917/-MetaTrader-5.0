"""Measure candle contact with one horizontal level."""
from dataclasses import dataclass
from collections.abc import Sequence
from core.contracts import Candle

@dataclass(frozen=True,slots=True)
class Touch:
    index:int
    timestamp:object
    level:float
    distance:float

def find_touches(candles:Sequence[Candle],level:float,tolerance:float,*,wick_based:bool=True)->tuple[Touch,...]:
    if isinstance(level,bool) or not isinstance(level,(int,float)): raise ValueError("level must be numeric")
    if isinstance(tolerance,bool) or not isinstance(tolerance,(int,float)) or tolerance<0: raise ValueError("tolerance must be non-negative")
    if not isinstance(wick_based,bool): raise ValueError("wick_based must be boolean")
    if any(not isinstance(c,Candle) for c in candles): raise TypeError("candles must contain Candle")
    out=[]
    for i,c in enumerate(candles):
        d=(0.0 if c.low<=level<=c.high else min(abs(c.low-level),abs(c.high-level))) if wick_based else abs(c.close-level)
        if d<=tolerance: out.append(Touch(i,c.timestamp,float(level),float(d)))
    return tuple(out)
