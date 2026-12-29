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
assert models[0]['band']=='69-100%' and models[0]['per_cost']=='0.000400'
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
if len(sys.argv)>1:Path(sys.argv[1]).write_text(json.dumps(models))
real=json.loads(Path(__file__).with_name('film').joinpath('studio/replay.json').read_text())
assert [sum(p['wrapped'] for p in l['points']) for l in real]==[0,2,16,0,0]
assert all(l['unit'] is None for l in real)
print('TEST DATA grouped range, format rules, usage, missing scores and repeated CSV passed')
