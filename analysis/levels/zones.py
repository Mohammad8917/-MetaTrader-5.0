"""Build price-zone bounds from price clusters."""
from dataclasses import dataclass
from collections.abc import Sequence
from analysis.levels.clustering import PriceCluster

@dataclass(frozen=True,slots=True)
class PriceZone:
    lower:float
    upper:float
    center:float
    observations:int

def build_zones(clusters:Sequence[PriceCluster],padding:float=0.0)->tuple[PriceZone,...]:
    if isinstance(padding,bool) or not isinstance(padding,(int,float)) or padding<0: raise ValueError("padding must be non-negative")
    if any(not isinstance(c,PriceCluster) for c in clusters): raise TypeError("clusters must contain PriceCluster")
    return tuple(PriceZone(c.lower-padding,c.upper+padding,(c.lower+c.upper)/2,len(c.members)) for c in clusters)
