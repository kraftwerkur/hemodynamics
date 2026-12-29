"""Prepare Precision 40. Execution requires explicit approval and an existing CLI bridge."""
import argparse,csv,json,os,sys,time
from pathlib import Path
from recording import collect

MODELS=['claude-haiku-5-5','claude-opus-5-6','claude-sonnet-5-6','gpt-6-luna','gpt-6.3-astra']
def schedule(source):
    with open(source,encoding='utf-8-sig',newline='') as f:
        cases={}
        for row in csv.DictReader(f):
            item={k:row[k] for k in ('case','question','reference','category')}
            if cases.setdefault(item['case'],item)!=item:raise ValueError('conflicting cases')
    if len(cases)!=40:raise ValueError('expected Precision 40')
    for ask in (1,2,3):
        for item in cases.values():
            for model in MODELS:
                yield dict(item,model=model,ask=ask)

def one(item,forward):
    request=dict(model=item['model'],messages=[dict(role='user',content=item['question'])])
    start=time.monotonic()
    code,raw,first=forward(json.dumps(request).encode())
    elapsed=round((time.monotonic()-start)*1000,3)
    record=collect(json.dumps(dict(request,case_id=item['case'],ask=item['ask'])).encode(),raw,code,elapsed,first)
    if record['error']:raise RuntimeError(record['error'])
    result=json.loads(raw)
    answer=result['choices'][0]['message']['content']
    if not isinstance(answer,str):raise ValueError('missing answer')
    seconds=result.get('seconds')
    if seconds is None:seconds=elapsed/1000
    return dict(item,answer=answer,score='' if item['category']=='Explain' else int(answer.strip()==item['reference'].strip()),
        seconds=seconds,end_to_end_s=elapsed/1000,observation=record['id'],
        **{k:record[k] for k in ('input_tokens','output_tokens','version','cost_estimate_usd','price_date','price_source')})

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('csv')
    parser.add_argument('destination',type=Path)
    parser.add_argument('--approved-cli-run',action='store_true')
    args=parser.parse_args()
    jobs=list(schedule(args.csv))
    print(len(jobs),'calls, no automated judges or retries')
    if not args.approved_cli_run:return
    from proxy import forward,srv
    try:
        args.destination.mkdir(exist_ok=False)
        os.environ['HD_RECORDS']=str(args.destination/'observations.jsonl')
        pricefile=args.destination/'prices.json'
        pricefile.write_bytes(Path(__file__).with_name('prices.json').read_bytes())
        os.environ['HD_PRICES']=str(pricefile)
        with (args.destination/'results.csv').open('x',newline='',encoding='utf8') as out:
            for i,item in enumerate(jobs):
                row=one(item,forward)
                if i==0:
                    writer=csv.DictWriter(out,fieldnames=row)
                    writer.writeheader()
                writer.writerow(row);out.flush()
    finally:
        srv.shutdown();srv.server_close()
if __name__=='__main__':main()
