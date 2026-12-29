"""Offline window integration checks. Run under the shared graphics slot."""
import csv,json,subprocess,sys,shutil,tempfile
from pathlib import Path

root=Path(__file__).resolve().parents[1]
studio=root/'monitor/film/studio'
data=json.loads((studio/'replay.json').read_text())
out=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else None

def run(*args):
    subprocess.run([str(root/'hd'),'--replay',str(path),*args],check=True,timeout=75)

def artificial(n):
    source=path.with_suffix('.csv')
    with source.open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow('model model_version category case score seconds question reference answer'.split())
        for i in range(n):
            for q in range(31-i):
                correct=(q*7+1)%17<i+6
                name="Aurora language model extended release"
                writer.writerow([name,f"v{i+1:02}",'Exact',f'T-{q}',int(correct),2+q%4,
                                 f'TEST DATA: return {q}',q,q if correct else 'error'])
    subprocess.run([sys.executable,str(root/'monitor/import.py'),str(source),str(path)],check=True)
    models=json.loads(path.read_text())
    assert len(models)==n and [len(l['points']) for l in models]==list(range(31,31-n,-1))

with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)/'fixture.json'
    for n in (1,2,3,4,5,6,7,8,12):
        if n<=5:
            path.write_text(json.dumps(data[:n]))
        else:
            artificial(n)
        for phone in [False,True]:
            mode=(["--phone"] if phone else []) + (["--test-data"] if n>5 else [])
            run('--audit',*mode)
            if n==8:
                run("--bench",*mode)
                if phone: run("--bench","--last-page",*mode)
            if out and n in [1,2,3,8]:
                dest=('test-data-' if n==8 else '')+str(n)+('-phone' if phone else '-desktop')
                run('--captures',*mode)
                shutil.copyfile(studio/'mid.png',out/(dest+'.png'))
                if phone and n==8:
                    run('--captures','--last-page',*mode)
                    shutil.copyfile(studio/'mid.png',out/(dest+'-2.png'))
        print(n,'models passed',flush=True)
