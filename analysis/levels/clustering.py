"""Deterministic grouping of nearby scalar prices."""
from dataclasses import dataclass
from collections.abc import Iterable
from math import isfinite

@dataclass(frozen=True,slots=True)
class PriceCluster:
    center:float
    members:tuple[float,...]
    lower:float
    upper:float

def cluster_prices(prices:Iterable[float],tolerance:float)->tuple[PriceCluster,...]:
    if isinstance(tolerance,bool) or not isinstance(tolerance,(int,float)) or not isfinite(tolerance) or tolerance<0: raise ValueError("invalid tolerance")
    values=[]
    for x in prices:
        if isinstance(x,bool) or not isinstance(x,(int,float)) or not isfinite(x): raise ValueError("prices must be finite")
        values.append(float(x))
    values.sort(); groups=[]
    for x in values:
        if not groups or x-groups[-1][-1]>tolerance: groups.append([x])
        else: groups[-1].append(x)
    return tuple(PriceCluster(sum(g)/len(g),tuple(g),g[0],g[-1]) for g in groups)
