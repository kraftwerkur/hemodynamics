"""Deterministic strict-score annotations for the offline replay importer."""
from decimal import Decimal as D, ROUND_HALF_UP
from statistics import median
from collections import defaultdict,Counter
from math import sqrt,ceil,floor
from pathlib import Path
import sys,re
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'bridge'))
from pricing import estimate

def fmt(n,p='.01'):
    return str(n.quantize(D(p),rounding=ROUND_HALF_UP))

def reason(reply,expected):
    text=reply.strip()
    target=expected.strip()
    wrong='Wrong / no unambiguous exact final answer'
    if not target or not text or text==target:return ''
    # Never strip signs, units, punctuation or decimal places from an answer.
    if re.search(r'(?i)\b(or|either|maybe|possibly|alternatively|options?|unsure|guess)\b|[?]',text):
        return wrong
    parts=re.split(r'\n[ \t]*\n',text.replace('\r\n','\n'))
    last=parts[-1].strip()
    if len(parts)>1 and any(re.fullmatch(r'[-+]?\d+(?:\.\d+)?|(?:final )?answer:.*',p.strip(),re.I) for p in parts[:-1]):
        return wrong
    # A rejected candidate list is not a conclusion. Require a later
    # paragraph with an explicit equality before accepting the final line.
    if re.search(r'(?i)\bcandidates?\b',text):
        if len(parts)<3 or re.search(r'(?i)\bcandidates?\b',parts[-2]):return wrong
        if not re.search(r'=\s*'+re.escape(target)+r'(?:[.]?\s|[.]?$)',parts[-2]):return wrong
    if last==target and len(parts)>1:
        return 'Right, broke the format / exact last paragraph'
    for prefix in ('','Answer: ','Final answer: ','The answer is '):
        for left,right in [('',''),('"','"'),("'", "'"),('`','`'),('**','**'),('```\n','\n```')]:
            if last==prefix+left+target+right:
                return 'Right, broke the format / extra label or wrapping'
    return wrong

def build(rows,rates,aliases=None):
    if not rows:raise ValueError('empty run')
    models=[]
    questions={}
    grouped=defaultdict(list)
    for r in rows:
        model=r['model']
        if r.get('model_version'):model+=' '+r['model_version']
        grouped[model].append(r)
    for model,items in grouped.items():
        samples=[dict(passes='-',pct='-',speed='-',grade='-')]
        times=[];marks=[];judged=[];points=[];seen=set()
        groups=defaultdict(list)
        ms=0;strict_ms=0;money=D(0);complete=True
        for r in items:
            case=r['case']
            ask=int(r.get('ask') or 1)
            pair=(r['question'],r['reference'],r['category'])
            if not case or re.search(r' #\d+$',case) or ask<1 or (case,ask) in seen or questions.setdefault(case,pair)!=pair:
                raise ValueError('duplicate or inconsistent case: '+case)
            seen.add((case,ask))
            secs=D(r['seconds'])
            if secs<0:raise ValueError('negative duration')
            dur=int(secs*1000);ms+=dur;times.append(secs)
            inp,out=(int(r[k]) if r.get(k) not in ('',None,'unknown') else None for k in ('input_tokens','output_tokens'))
            cost,source,when=estimate(rates,r.get('version',model),inp,out)
            why=''
            if r.get('error') and r['error'] not in ('None','null','-'):
                status='ERROR';complete=False
            elif r['category']=='Explain':
                status='JUDGED' if r['score'] else 'UNSCORED'
                if r['score']:judged.append(D(r['score']))
            else:
                hit=int(r['answer'].strip()==r['reference'].strip())
                if D(r['score'])!=hit:raise ValueError('inconsistent strict score')
                status='PASS' if hit else 'MISS'
                if not hit:why=reason(r['answer'],r['reference']) or 'Wrong / empty reply'
                groups[case].append(hit);marks.append(hit);strict_ms+=dur
                if cost is None:complete=False
                else:money+=cost
            samples.append(dict(passes=str(sum(marks))+' PASS' if marks else '-',
                pct=fmt(D(sum(marks))*100/len(marks),'.1')+'%' if marks else '-',
                speed=fmt(median(times))+'s',grade=fmt(sum(judged)*10/len(judged)) if judged else '-'))
            points.append(dict(id=case if ask==1 else f'{case} #{ask}',case_id=case,ask=ask,
                prompt=r['question'],expected=r['reference'],reply=r['answer'],status=status,duration=dur,end=ms,
                why=why,wrapped=why.startswith('Right'),input_tokens=inp,output_tokens=out,
                cost_estimate_usd=str(cost) if cost is not None else None,price_source=source,price_date=when,
                usage='In {}  Out {}  Est. {}'.format(inp if inp is not None else '-',out if out is not None else '-',
                    'USD '+str(cost) if cost is not None else 'not measured')))
        hits=sum(marks);last=samples[-1]
        means={case:sum(v)/len(v) for case,v in groups.items()}
        band='-'
        if means:
            avg=sum(means.values())/len(means)
            # Wilson score interval. One observation per distinct question.
            n=len(means)
            z=1.959963984540054
            scale=1+z*z/n
            center=(avg+z*z/(2*n))/scale
            half=z*sqrt((avg*(1-avg)+z*z/(4*n))/n)/scale
            band=f'{max(0,floor(100*(center-half)))}-{min(100,ceil(100*(center+half)))}%'
        unit=money/hits if hits and complete else None
        if len({p['id'] for p in points})!=len(points):raise ValueError('duplicate ask ID')
        counts=Counter(p["case_id"] for p in points)
        uniform=len(set(counts.values()))==1 and max(counts.values())==max(p["ask"] for p in points)
        models.append(dict(uniform=uniform,name=(aliases or {}).get(model,model),hits=hits,pct=last['pct'],speed=last['speed'],
            grade=last['grade'],total=ms,time=fmt(D(ms)/1000),points=points,samples=samples,
            groups=[dict(key=k,mean=v) for k,v in means.items()],band=band,
            per_time=fmt(D(strict_ms)/1000/hits)+'s' if hits else '-',
            unit=float(unit) if unit is not None else None,
            per_cost=fmt(unit,'.000001') if unit is not None else 'not measured'))
    return models
