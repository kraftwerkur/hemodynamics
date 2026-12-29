"""TEST DATA only, except for assertions on the shipped fixture."""
import json,sys
from pathlib import Path
from analysis_run import build,reason
from pricing import estimate
from tempfile import TemporaryDirectory
import csv,subprocess
for text in ('5 or 8','The value is 5 less than 8','-5','5.0','05','15','5.4','-0.5',
             'Candidates: 2, 5\n\n5','4\n\n5','Maybe 5\n\n5','Answer: 6\n\n5','5?'):
    assert reason(text,'5').startswith('Wrong'),text
for text,target in [('"5"','5'),('Answer: -5','-5'),('**+4.312**','+4.312'),
                    ('```\n-5.25\n```','-5.25'),('Explanation\n\n5','5')]:
    assert reason(text,target).startswith('Right'),text
assert reason('The answer is 4.312','+4.312').startswith('Wrong')
assert reason('The answer is -5.23','-5.2').startswith('Wrong')
rates={k:dict(input_per_million=i+1,output_per_million=2,date='2026-01-01',
              url='https://example.org/test') for i,k in enumerate(['North','East','West'])}
assert estimate(rates,'unknown',1,2)[0] is None
assert estimate(rates,'East',None,2)[0] is None
assert estimate({'East':dict(rates['East'],date='bad')},'East',1,2)[0] is None
rows=[]
for i,name in enumerate(rates):
    for ask in range(1,4):
        for q in range(20):
            hit=i==0 or (q+ask)%8<4-i
            rows.append(dict(model=name,case=f'Case-{q}',ask=ask,question=f'TEST DATA {q}',reference='5',
                answer='5' if hit else ('Answer: 5' if q%2 else '6'),category='Exact',
                score=str(int(hit)),seconds=str(1.5+(q%5-2)*0.5),input_tokens=200,output_tokens=100))
models=build(rows,rates)
assert models[0]['pct']=='100.0%' and models[0]['per_time']=='1.50s'
assert models[0]['band']=='83-100%' and models[0]['per_cost']=='0.000400'
assert len(models[0]['groups'])==20 and len(models[0]['points'])==60
assert build(rows[:20],rates)[0]['band']==models[0]['band']
assert build([dict(rows[0],output_tokens='')],rates)[0]['unit'] is None
assert build([dict(rows[0],error='timeout')],rates)[0]['pct']=='-'
assert build([dict(rows[0],score='0',answer='wrong')],rates)[0]['per_time']=='-'
try:build(rows+[rows[0]],rates)
except ValueError:pass
else:raise AssertionError('duplicate ask')
with TemporaryDirectory() as d:
    source=Path(d)/'test.csv'
    with source.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
    prices=Path(d)/'prices.json';prices.write_text(json.dumps(rates))
    out=Path(d)/'run.json'
    subprocess.run([sys.executable,str(Path(__file__).with_name('import.py')),source,out,prices],check=True)
    assert json.loads(out.read_text())==models
if len(sys.argv)>1 and sys.argv[1]!='--window':Path(sys.argv[1]).write_text(json.dumps(models))
real=json.loads(Path(__file__).with_name('film').joinpath('studio/replay.json').read_text())
assert [sum(p['wrapped'] for p in l['points']) for l in real]==[0,2,16,0,0]
assert all(l['unit'] is None for l in real)
print('TEST DATA grouped range, format rules, usage, missing scores and repeated CSV passed')

# Independent reference: invert the score test on whole percent points
# instead of computing the Wilson roots, and enumerate binomial counts.
from statistics import NormalDist
from math import comb
from fractions import Fraction

def check_stats(data, copies=1):
    scores=[]
    for lane in data:
        groups={}
        for point in lane['points']:
            if point['status'] in ('PASS','MISS'):
                groups.setdefault(point['case_id'],[]).extend([int(point['status']=='PASS')]*copies)
        means={k:Fraction(sum(v),len(v)) for k,v in groups.items()}
        scores.append(means)
        n=len(means)
        mean=sum(means.values())/n
        z=NormalDist().inv_cdf(.975)
        def inside(i):
            p=i/100
            return n*(float(mean)-p)**2<=z*z*p*(1-p)
        # Find the outer grid points bracketing the accepted region.
        lo=0 if mean==0 else max(i for i in range(101) if i/100<=mean and not inside(i))
        hi=100 if mean==1 else min(i for i in range(101) if i/100>=mean and not inside(i))
        assert lane['band']==f'{lo}-{hi}%'
    result=[]
    for a in scores:
        for b in scores:
            keys=a.keys() & b.keys()
            w=sum(a[k]>b[k] for k in keys)
            l=sum(a[k]<b[k] for k in keys)
            p=min(1,Fraction(2*sum(comb(w+l,k) for k in range(min(w,l)+1)),2**(w+l)))
            result.append((w,l,len(keys)-w-l,p,w>l and p<Fraction(1,20*comb(len(data),2))))
    return result
for dataset in (real,models):
    assert check_stats(dataset)==check_stats(dataset,3)
assert real[0]['band']=='89-100%'
assert check_stats(real)[1]==(4,0,30,Fraction(1,8),False)
assert check_stats(real)[2]==(18,0,16,Fraction(1,131072),True)
assert check_stats(models)[1]==(18,0,2,Fraction(1,131072),True)
tripled=build([dict(r,ask=3*(r['ask']-1)+i) for r in rows for i in (1,2,3)],rates)
assert [m['band'] for m in tripled]==[m['band'] for m in models]
assert check_stats(tripled)==check_stats(models)
print('Independent ranges, sign counts, corrected verdicts and triplication passed')

if '--window' in sys.argv:
    hd=Path(__file__).resolve().parents[1]/'hd'
    with TemporaryDirectory() as d:
        path=Path(d)/'fixture.json'
        def verdict(lanes):
            path.write_text(json.dumps(lanes))
            return subprocess.check_output([hd,'--replay',path,'--test-data','--audit'],text=True,timeout=75).strip()
        assert verdict(models)==verdict(tripled)=='North vs East / clear lead'
        # TEST DATA: replicate the recorded run without adding evidence.
        repeated=build([dict(model=l['name'],question=p['prompt'],reference=p['expected'],
            case=p['id'],answer=p['reply'],seconds=p['duration']/1000,ask=i,
            category='Exact' if p['status'] in ('PASS','MISS') else 'Explain',
            score=str(int(p['status']=='PASS')) if p['status'] in ('PASS','MISS') else '')
            for l in real for i in (1,2,3) for p in l['points']],{})
        assert [l['band'] for l in repeated]==[l['band'] for l in real]
        for i,expected in [(1,'too close to call'),(2,'clear lead'),(4,'Tied on accuracy / Haiku 2.3x faster')]:
            before=verdict([real[0],real[i]])
            assert before.endswith(expected) and before==verdict([repeated[0],repeated[i]])
        print('Blood repeat verdicts passed')
