"""Wilder ATR calculation; no structural interpretation."""
from collections.abc import Sequence
from core.contracts import Candle

def average_true_range(candles:Sequence[Candle],period:int=14)->tuple[float|None,...]:
    if isinstance(period,bool) or not isinstance(period,int) or period<1: raise ValueError("period must be positive")
    if any(not isinstance(c,Candle) for c in candles): raise TypeError("candles must contain Candle")
    if any(candles[i].timestamp<=candles[i-1].timestamp for i in range(1,len(candles))): raise ValueError("candles must be chronological")
    out:[float|None]=[None]*len(candles)
    if len(candles)<period: return tuple(out)
    tr=[]
    for i,c in enumerate(candles):
        tr.append(c.high-c.low if i==0 else max(c.high-c.low,abs(c.high-candles[i-1].close),abs(c.low-candles[i-1].close)))
    v=sum(tr[:period])/period; out[period-1]=v
    for i in range(period,len(tr)): v=(v*(period-1)+tr[i])/period; out[i]=v
    return tuple(out)
