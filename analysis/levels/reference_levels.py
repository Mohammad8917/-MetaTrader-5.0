"""Prior rolling-window high, low and close reference values."""
from dataclasses import dataclass
from collections.abc import Sequence
from core.contracts import Candle

@dataclass(frozen=True,slots=True)
class ReferenceLevel:
    name:str
    index:int
    timestamp:object
    price:float

def rolling_reference_levels(candles:Sequence[Candle],lookback:int)->tuple[ReferenceLevel,...]:
    if isinstance(lookback,bool) or not isinstance(lookback,int) or lookback<1: raise ValueError("lookback must be positive")
    if any(not isinstance(c,Candle) for c in candles): raise TypeError("candles must contain Candle")
    if any(candles[i].timestamp<=candles[i-1].timestamp for i in range(1,len(candles))): raise ValueError("candles must be chronological")
    out=[]
    for i in range(lookback,len(candles)):
        w=candles[i-lookback:i]; hi=max(w,key=lambda c:c.high); lo=min(w,key=lambda c:c.low)
        out.extend((ReferenceLevel("prior_window_high",i,candles[i].timestamp,hi.high),ReferenceLevel("prior_window_low",i,candles[i].timestamp,lo.low),ReferenceLevel("prior_close",i,candles[i].timestamp,w[-1].close)))
    return tuple(out)
