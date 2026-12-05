"""Detect close-confirmed crossings of supplied zone boundaries."""
from dataclasses import dataclass
from collections.abc import Sequence
from core.contracts import Candle
from analysis.levels.zones import PriceZone

@dataclass(frozen=True,slots=True)
class Breakout:
    index:int
    timestamp:object
    direction:str
    boundary:float
    zone:PriceZone

def detect_breakouts(candles:Sequence[Candle],zones:Sequence[PriceZone])->tuple[Breakout,...]:
    if any(not isinstance(c,Candle) for c in candles) or any(not isinstance(z,PriceZone) for z in zones): raise TypeError("invalid input")
    if any(candles[i].timestamp<=candles[i-1].timestamp for i in range(1,len(candles))): raise ValueError("candles must be chronological")
    out=[]
    for i in range(1,len(candles)):
        a,b=candles[i-1],candles[i]
        for z in zones:
            if a.close<=z.upper and b.close>z.upper: out.append(Breakout(i,b.timestamp,"bullish",z.upper,z))
            elif a.close>=z.lower and b.close<z.lower: out.append(Breakout(i,b.timestamp,"bearish",z.lower,z))
    return tuple(out)
