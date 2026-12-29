"""Read-only audit of the five lanes against the original CSV export."""
from decimal import Decimal as D, ROUND_HALF_UP
import csv,json,hashlib,sys
from pathlib import Path
from statistics import median

source=Path(sys.argv[1])
assert hashlib.sha256(source.read_bytes()).hexdigest()=='baa3231fbf5b743dbfa92cc68f673d0f0892882f265d34ea1db6f44a7e659d01'
with source.open(encoding='utf-8-sig',newline='') as f:
    data=list(csv.DictReader(f))
lanes=json.loads(Path(__file__).with_name('film').joinpath('studio/replay.json').read_text())
assert len(data)==200 and len(lanes)==5 and max(D(r['seconds']) for r in data)==D('18.36')
for lane in lanes:
    rows=[r for r in data if lane['name'].lower() in r['model']]
    assert len(rows)==len(set(r['case'] for r in rows))==40
    assert all(r['cost_usd']=='unknown' for r in rows)
    end=0
    for r,p in zip(rows,lane['points'],strict=True):
        assert (r['case'],r['answer'],r['reference'],r['question'])==(p['id'],p['reply'],p['expected'],p['prompt'])
        assert p['duration']==D(r['seconds'])*1000
        end+=p['duration']
        assert end==p['end']
        if r['category']=='Explain':
            assert p['status']==('JUDGED' if r['score'] else 'UNSCORED')
        else:
            assert p['status']==('PASS' if r['answer'].strip()==r['reference'].strip() else 'MISS')
    assert lane['total']==end
    def rounded(x,places='.01'):return D(x).quantize(D(places),rounding=ROUND_HALF_UP)
    assert D(lane['time'])==rounded(D(end)/1000)
    assert D(lane['speed'][:-1])==rounded(median(D(r['seconds']) for r in rows))
    scores=[D(r['score']) for r in rows if r['category']=='Explain' and r['score']]
    assert D(lane['grade'])==rounded(sum(scores)*10/len(scores))
    assert lane['hits']==sum(p['status']=='PASS' for p in lane['points'])
    assert D(lane['pct'][:-1])==rounded(D(lane['hits'])*100/34,'.1')
print([(l['name'],l['time']) for l in sorted(lanes,key=lambda l:l['total'])])
