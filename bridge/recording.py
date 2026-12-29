"""One local observation per upstream attempt. No credentials or prompts."""
import json, hashlib, os, time, uuid
from pricing import estimate
from pathlib import Path

def observation(request, body, status, elapsed, rates=None, first=None):
    usage=body.get('usage') or {}
    details=usage.get('completion_tokens_details') or usage.get('output_tokens_details') or {}
    inp=usage.get('prompt_tokens',usage.get('input_tokens'))
    out=usage.get('completion_tokens',usage.get('output_tokens'))
    total=usage.get('total_tokens')
    if total is None and None not in (inp,out):total=inp+out
    version=body.get('model')
    amount,source,when=estimate(rates,version,inp,out)
    settings={k:request[k] for k in ('temperature','top_p','max_tokens','max_completion_tokens','seed','reasoning_effort','stream') if k in request}
    error=body.get('error')
    code=error.get('code') if isinstance(error,dict) else None
    key=json.dumps(request.get('messages'),ensure_ascii=False,sort_keys=True).encode()
    return dict(id=str(uuid.uuid4()),messages_sha256=hashlib.sha256(key).hexdigest(),
        model=request.get('model'),version=version,settings_json=json.dumps(settings) if settings else None,
        tokens=total,input_tokens=inp,output_tokens=out,
        thinking_tokens=details.get('reasoning_tokens',usage.get('reasoning_tokens')),
        first_word_ms=body.get('first_word_ms',first),latency_ms=elapsed,
        status=status,error=str(code or 'upstream error') if error is not None or status>=400 else None,
        retries=body.get('retries'),bridge_retries=0,cost_estimate_usd=float(amount) if amount is not None else None,price_source=source,
        price_date=when,case_id=request.get("case_id"),ask=request.get("ask"))

def collect(payload, raw, status, elapsed, first=None):
    try: request=json.loads(payload)
    except ValueError: request={}
    try: body=json.loads(raw)
    except ValueError:
        body={}
        for line in raw.splitlines():
            if line.startswith(b'data:'):
                try: event=json.loads(line[5:])
                except ValueError:continue
                body.update({k:v for k,v in event.items() if v is not None})
        if not body:body={'error':{'code':'unreadable_response'}}
    pricefile=os.getenv('HD_PRICES')
    try: rates=json.loads(Path(pricefile).read_text()) if pricefile else {}
    except (ValueError,OSError):rates={}
    row=observation(request,body,status,elapsed,rates,first)
    with open(os.getenv('HD_RECORDS','observations.jsonl'),'a',encoding='utf8') as f:
        f.write(json.dumps(row,allow_nan=False)+'\n')
    return row
