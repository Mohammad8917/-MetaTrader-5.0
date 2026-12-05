"""Close-confirmed BOS/CHOCH against previously confirmed pivots."""
from dataclasses import dataclass
from enum import StrEnum
from collections.abc import Sequence
from core.contracts import Candle
from analysis.swings.pivots import Pivot, PivotKind
from analysis.structure.trend import Trend

class BreakKind(StrEnum):
    BOS="bos"
    CHOCH="choch"

@dataclass(frozen=True,slots=True)
class StructureBreak:
    index:int
    timestamp:object
    direction:str
    kind:BreakKind
    level:float
    pivot_index:int

def detect_structure_breaks(candles:Sequence[Candle],pivots:Sequence[Pivot],initial_trend:Trend=Trend.UNKNOWN)->tuple[StructureBreak,...]:
    if not isinstance(initial_trend,Trend): raise ValueError("initial_trend must be Trend")
    if any(not isinstance(c,Candle) for c in candles) or any(not isinstance(p,Pivot) for p in pivots): raise TypeError("invalid input")
    bias=initial_trend; used=set(); out=[]
    for i,c in enumerate(candles):
        ready=[p for p in pivots if p.confirmation_index<i and (p.index,p.kind) not in used]
        hi=[p for p in ready if p.kind is PivotKind.HIGH and c.close>p.price]
        lo=[p for p in ready if p.kind is PivotKind.LOW and c.close<p.price]
        choices=[]
        if hi: choices.append(("bullish",max(hi,key=lambda p:p.price)))
        if lo: choices.append(("bearish",min(lo,key=lambda p:p.price)))
        for d,p in choices:
            change=(bias is Trend.BEARISH and d=="bullish") or (bias is Trend.BULLISH and d=="bearish")
            out.append(StructureBreak(i,c.timestamp,d,BreakKind.CHOCH if change else BreakKind.BOS,p.price,p.index))
            used.add((p.index,p.kind)); bias=Trend.BULLISH if d=="bullish" else Trend.BEARISH
    return tuple(out)
