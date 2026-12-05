"""Fit a straight line through the latest two confirmed same-kind pivots."""
from dataclasses import dataclass
from collections.abc import Sequence
from analysis.swings.pivots import Pivot, PivotKind

@dataclass(frozen=True,slots=True)
class Trendline:
    kind:PivotKind
    start_index:int
    end_index:int
    start_price:float
    end_price:float
    slope:float
    intercept:float
    def value_at(self,index:int)->float:
        if isinstance(index,bool) or not isinstance(index,int): raise ValueError("index must be integer")
        return self.slope*index+self.intercept

def fit_trendline(pivots:Sequence[Pivot],kind:PivotKind)->Trendline:
    if not isinstance(kind,PivotKind): raise ValueError("kind must be PivotKind")
    pts=sorted((p for p in pivots if p.kind is kind),key=lambda p:p.index)
    if len(pts)<2: raise ValueError("two matching pivots required")
    a,b=pts[-2:]
    if b.index<=a.index: raise ValueError("pivot indices must increase")
    slope=(b.price-a.price)/(b.index-a.index)
    return Trendline(kind,a.index,b.index,a.price,b.price,slope,a.price-slope*a.index)
