"""Flat-rate list prices. Unknown or incomplete observations stay unknown."""
from datetime import date
from decimal import Decimal as D, InvalidOperation

def estimate(rates,model,inp,out):
    missing=(None,None,None)
    if not isinstance(rates,dict) or not model:return missing
    rate=rates.get(model)
    if not isinstance(rate,dict):return missing
    if any(type(t) is not int or t<0 for t in (inp,out)):return missing
    try:
        when=date.fromisoformat(rate['date']).isoformat()
        source=rate['url']
        if not isinstance(source,str) or not source.startswith('https://') or len(source)<=8:return missing
        a,b=(D(str(rate[k])) for k in ('input_per_million','output_per_million'))
        if not all(x.is_finite() and x>=0 for x in (a,b)):return missing
        return (a*inp+b*out)/1000000,source,when
    except (InvalidOperation,ValueError,KeyError,TypeError):return missing
