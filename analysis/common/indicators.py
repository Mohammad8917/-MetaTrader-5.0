"""Pure SMA, EMA and Wilder RSI calculations."""
from collections.abc import Sequence
from math import isfinite

def _data(values):
    if isinstance(values,(str,bytes)) or not isinstance(values,Sequence): raise TypeError("values must be a sequence")
    out=[]
    for x in values:
        if isinstance(x,bool) or not isinstance(x,(int,float)) or not isfinite(x): raise ValueError("values must be finite")
        out.append(float(x))
    return out

def _period(p):
    if isinstance(p,bool) or not isinstance(p,int) or p<1: raise ValueError("period must be positive")

def simple_moving_average(values:Sequence[float],period:int):
    _period(period); d=_data(values); out=[None]*len(d)
    if len(d)>=period:
        s=sum(d[:period]); out[period-1]=s/period
        for i in range(period,len(d)): s+=d[i]-d[i-period]; out[i]=s/period
    return tuple(out)

def exponential_moving_average(values:Sequence[float],period:int):
    _period(period); d=_data(values); out=[None]*len(d)
    if len(d)<period: return tuple(out)
    v=sum(d[:period])/period; out[period-1]=v; a=2/(period+1)
    for i in range(period,len(d)): v=a*d[i]+(1-a)*v; out[i]=v
    return tuple(out)

def relative_strength_index(values:Sequence[float],period:int=14):
    _period(period); d=_data(values); out=[None]*len(d)
    if len(d)<=period: return tuple(out)
    ch=[d[i]-d[i-1] for i in range(1,len(d))]
    g=sum(max(x,0) for x in ch[:period])/period; l=sum(max(-x,0) for x in ch[:period])/period
    def r(g,l): return 100.0 if l==0 and g>0 else 50.0 if l==0 else 0.0 if g==0 else 100-100/(1+g/l)
    out[period]=r(g,l)
    for i in range(period+1,len(d)):
        x=ch[i-1]; g=(g*(period-1)+max(x,0))/period; l=(l*(period-1)+max(-x,0))/period; out[i]=r(g,l)
    return tuple(out)
