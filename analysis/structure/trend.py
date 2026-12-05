"""HH/HL and LH/LL trend classification from confirmed pivots."""
from dataclasses import dataclass
from enum import StrEnum
from collections.abc import Sequence
from analysis.swings.pivots import Pivot, PivotKind

class Trend(StrEnum):
    BULLISH="bullish"
    BEARISH="bearish"
    SIDEWAYS="sideways"
    UNKNOWN="unknown"

@dataclass(frozen=True,slots=True)
class TrendAssessment:
    trend:Trend
    higher_highs:int
    higher_lows:int
    lower_highs:int
    lower_lows:int
    compared_swings:int

def classify_trend(pivots:Sequence[Pivot],min_swings:int=2)->TrendAssessment:
    if isinstance(min_swings,bool) or not isinstance(min_swings,int) or min_swings<1: raise ValueError("min_swings must be positive")
    if any(not isinstance(p,Pivot) for p in pivots): raise TypeError("pivots must contain Pivot")
    h=[p.price for p in pivots if p.kind is PivotKind.HIGH]; l=[p.price for p in pivots if p.kind is PivotKind.LOW]
    hh=sum(b>a for a,b in zip(h,h[1:])); lh=sum(b<a for a,b in zip(h,h[1:]))
    hl=sum(b>a for a,b in zip(l,l[1:])); ll=sum(b<a for a,b in zip(l,l[1:]))
    n=max(0,min(len(h)-1,len(l)-1))
    t=Trend.UNKNOWN if n<min_swings else Trend.BULLISH if hh>=min_swings and hl>=min_swings and hh>lh and hl>ll else Trend.BEARISH if lh>=min_swings and ll>=min_swings and lh>hh and ll>hl else Trend.SIDEWAYS
    return TrendAssessment(t,hh,hl,lh,ll,n)
