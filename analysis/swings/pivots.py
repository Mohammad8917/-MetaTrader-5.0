"""Strict non-repainting local pivot detection."""
from dataclasses import dataclass
from enum import StrEnum
from collections.abc import Sequence
from core.contracts import Candle

class PivotKind(StrEnum):
    HIGH="high"
    LOW="low"

@dataclass(frozen=True,slots=True)
class Pivot:
    index:int
    confirmation_index:int
    timestamp:object
    price:float
    kind:PivotKind

def detect_pivots(candles:Sequence[Candle],left_bars:int=2,right_bars:int=2)->tuple[Pivot,...]:
    for x in (left_bars,right_bars):
        if isinstance(x,bool) or not isinstance(x,int) or x<1: raise ValueError("pivot widths must be positive")
    if any(not isinstance(c,Candle) for c in candles): raise TypeError("candles must contain Candle")
    if any(candles[i].timestamp<=candles[i-1].timestamp for i in range(1,len(candles))): raise ValueError("candles must be chronological")
    out=[]
    for i in range(left_bars,len(candles)-right_bars):
        w=candles[i-left_bars:i+right_bars+1]; other=[c for j,c in enumerate(w) if j!=left_bars]; c=candles[i]
        if all(c.high>x.high for x in other): out.append(Pivot(i,i+right_bars,c.timestamp,c.high,PivotKind.HIGH))
        if all(c.low<x.low for x in other): out.append(Pivot(i,i+right_bars,c.timestamp,c.low,PivotKind.LOW))
    return tuple(sorted(out,key=lambda p:(p.confirmation_index,p.index,p.kind.value)))
