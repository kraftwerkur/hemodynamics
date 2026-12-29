"""Convert a recorded results CSV to the native replay fixture, offline."""
import csv,json,sys
from decimal import Decimal as D, ROUND_HALF_UP
from statistics import median
from pathlib import Path
rows=list(csv.DictReader(open(sys.argv[1], encoding='utf-8-sig',newline='')))
def fmt(n,p='.01'):return str(n.quantize(D(p),rounding=ROUND_HALF_UP))
models=[]
questions={}
if not rows: raise ValueError("empty run")
for r in rows:
    if r.get('model_version'):
        r['model'] += ' ' + r['model_version']
for model in dict.fromkeys(r['model'] for r in rows):
    a=[r for r in rows if r['model']==model]
    seen=set()
    for r in a:
        key=r['case']
        pair=(r['question'],r['reference'])
        if not key or key in seen or questions.setdefault(key,pair)!=pair:
            raise ValueError("duplicate or inconsistent case: "+key)
        seen.add(key)
        if D(r['seconds'])<0: raise ValueError("negative duration")
    exact=[r for r in a if r['category']!='Explain']
    grades=[D(r['score']) for r in a if r['category']=='Explain' and r['score']]
    if not all(D(r['score'])==int(r['answer'].strip()==r['reference'].strip()) for r in exact): raise ValueError("inconsistent strict score")
    hits=sum(int(D(r['score'])) for r in exact)
    # Snapshot only completed answers. The UI indexes by elapsed time.
    samples=[dict(passes='-',pct='-',speed='-',grade='-')]
    times=[];marks=[];judged=[]
    ms=0;points=[]
    for r in a:
        dur=int(D(r['seconds'])*1000);ms+=dur
        status=('JUDGED' if r['score'] else 'UNSCORED') if r['category']=='Explain' else ('PASS' if D(r['score']) else 'MISS')
        times.append(D(r['seconds']))
        if status in ('PASS','MISS'):marks.append(int(status=='PASS'))
        if status=='JUDGED':judged.append(D(r['score']))
        samples.append(dict(
            passes=str(sum(marks))+' PASS' if marks else '-',
            pct=fmt(D(sum(marks))*100/len(marks),'.1')+'%' if marks else '-',
            speed=fmt(median(times))+'s',
            grade=fmt(sum(judged)*10/len(judged)) if judged else '-'))
        points.append(dict(id=r['case'],prompt=r['question'],expected=r['reference'],reply=r['answer'],status=status,duration=dur,end=ms))
    last=samples[-1]
    models.append(dict(name=model,hits=hits,pct=last['pct'],speed=last['speed'],grade=last['grade'],total=ms,time=fmt(D(ms)/1000),points=points,samples=samples))
Path(sys.argv[2] if len(sys.argv)>2 else "run.json").write_text(json.dumps(models,ensure_ascii=False))
