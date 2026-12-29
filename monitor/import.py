"""Convert a Precision 40 CSV to the native replay fixture, offline."""
import csv,json,sys
from decimal import Decimal as D, ROUND_HALF_UP
from statistics import median
from pathlib import Path
rows=list(csv.DictReader(open(sys.argv[1], encoding='utf-8-sig',newline='')))
def fmt(n,p='.01'):return str(n.quantize(D(p),rounding=ROUND_HALF_UP))
models=[]
for model in dict.fromkeys(r['model'] for r in rows):
    a=[r for r in rows if r['model']==model]
    assert len(a)==40 and [r['case'] for r in a]==[r['case'] for r in rows[:40]]
    assert all(r['question']==q['question'] and r['reference']==q['reference'] for r,q in zip(a,rows))
    exact=[r for r in a if r['category']!='Explain']
    grades=[D(r['score']) for r in a if r['category']=='Explain' and r['score']]
    assert len(exact)==34 and all(D(r['score'])==int(r['answer'].strip()==r['reference'].strip()) for r in exact)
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
    name=next(n for n in ['Haiku','Opus','Sonnet','Luna','Astra'] if n.lower() in model)
    models.append(dict(name=name,hits=hits,pct=fmt(D(hits)*100/34,'.1')+'%',speed=fmt(median([D(r['seconds']) for r in a]))+'s',grade=fmt(sum(grades)*10/len(grades)) if grades else 'unscored',total=ms,time=fmt(D(ms)/1000),points=points,samples=samples))
assert len(models)==5
Path('film/studio/replay.json').write_text(json.dumps(models,ensure_ascii=False))
