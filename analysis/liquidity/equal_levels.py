"""Group confirmed highs and lows into equal liquidity references."""
from dataclasses import dataclass
from collections.abc import Sequence
from analysis.swings.pivots import Pivot, PivotKind

@dataclass(frozen=True,slots=True)
class EqualLevel:
    kind:PivotKind
    price:float
    pivot_indices:tuple[int,...]
    tolerance:float

def find_equal_levels(pivots:Sequence[Pivot],tolerance:float,min_touches:int=2)->tuple[EqualLevel,...]:
    if isinstance(tolerance,bool) or not isinstance(tolerance,(int,float)) or tolerance<0: raise ValueError("invalid tolerance")
    if isinstance(min_touches,bool) or not isinstance(min_touches,int) or min_touches<2: raise ValueError("min_touches must be at least two")
    if any(not isinstance(p,Pivot) for p in pivots): raise TypeError("pivots must contain Pivot")
    out=[]
    for kind in (PivotKind.HIGH,PivotKind.LOW):
        pts=sorted((p for p in pivots if p.kind is kind),key=lambda p:p.price); groups=[]
        for p in pts:
            if not groups or p.price-groups[-1][-1].price>tolerance: groups.append([p])
            else: groups[-1].append(p)
        for g in groups:
            if len(g)>=min_touches: out.append(EqualLevel(kind,sum(p.price for p in g)/len(g),tuple(sorted(p.index for p in g)),float(tolerance)))
    return tuple(sorted(out,key=lambda x:(x.kind.value,x.price)))
