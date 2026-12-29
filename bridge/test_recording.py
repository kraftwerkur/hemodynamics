from recording import observation,collect
import os,tempfile,json
from unittest.mock import patch
from io import BytesIO
import proxy
try:
    with tempfile.TemporaryDirectory() as d:
        os.environ['HD_RECORDS']=d+'/log'
        os.environ.pop('HD_PRICES',None)
        req=b'{"model":"sample","temperature":0,"messages":[]}'
        a=collect(req,b'{}',200,12)
        for k in ('tokens','thinking_tokens','first_word_ms','version','cost_estimate_usd','retries'):assert a[k] is None
        assert collect(req,b'{"error":{"code":"limited"}}',429,12)['error']=='limited'
        stream=b'data: {"choices":[{"delta":{"content":"Hi"}}]}\n\ndata: {"usage":{"total_tokens":7}}\n\ndata: [DONE]\n'
        with patch('proxy.subprocess.Popen') as mock:
            p=mock.return_value.__enter__.return_value
            p.stdout=BytesIO(stream+b'200');p.stdin=BytesIO();p.wait.return_value=0
            status,raw,first=proxy.forward(req)
            assert raw==stream and status==200 and first is not None
            b=collect(req,raw,status,15,first)
            assert b['tokens']==7
        c=observation({},dict(model='example',usage=dict(prompt_tokens=100,completion_tokens=50,completion_tokens_details={'reasoning_tokens':10})),200,100,{'example':dict(input_per_million=1,output_per_million=2,date='2026-12-01',url='https://example.org')})
        assert c['thinking_tokens']==10 and c['tokens']==150 and c['cost_estimate_usd']==0.0002
        import subprocess
        rows=json.loads(subprocess.check_output(["./hd","observations",d+"/log"]))
        assert rows[0]==a and rows[2]==b and rows[1]["error"]=="limited"
        print('canned replies passed')
finally:
    proxy.srv.shutdown()
    proxy.srv.server_close()

# TEST DATA. No provider or proxy traffic.
from repeat import one
with tempfile.TemporaryDirectory() as d:
    os.environ['HD_RECORDS']=d+'/attempts'
    os.environ['HD_PRICES']=d+'/prices'
    from pathlib import Path
    price={'input_per_million':1,'output_per_million':2,'url':'https://example.org'}
    def canned(payload):
        assert 'ask' not in json.loads(payload)
        return 200,b'{"model":"test","choices":[{"message":{"content":"yes"}}],"usage":{"input_tokens":100,"output_tokens":50}}',None
    for n in (1,2,3):
        if n==2:price['date']='2026-01-01'
        Path(d+'/prices').write_text(json.dumps({'test':price}))
        r=one(dict(ask=n,model='test',case='q',question='TEST DATA',reference='yes',category='Exact'),canned)
        assert r['cost_estimate_usd']==(None if n==1 else .0002)
    records=json.loads(subprocess.check_output(['./hd','observations',d+'/attempts']))
    assert [r['ask'] for r in records]==[1,2,3] and records[-1]['case_id']=='q'
    assert records[-1]['price_date']=='2026-01-01'
    print('repeat recording passed')
