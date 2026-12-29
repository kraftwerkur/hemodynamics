"""Run from the package root with uv and the reference virtual environment."""
import json
import os
from pathlib import Path
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

ref = Path(sys.argv[1]).resolve() / 'src'
os.environ.update(PYTHONPATH=str(ref), PYTHONDONTWRITEBYTECODE='1')
py = ['uv', 'run', '--offline', '--no-project', sys.executable, 'proof/reference.py']
bl = ['./evalbench']
cases, answers = [json.loads(Path('examples', f'{n}.json').read_text())
                  for n in ('bench', 'answers')]


def timed(cmd, status=0):
    start = perf_counter()
    rc = subprocess.run(cmd, stdout=subprocess.DEVNULL).returncode
    elapsed = (perf_counter() - start) * 1000
    assert rc == status, (cmd, rc)
    return elapsed


def check():
    left, right = [json.loads(f.read_text()) for f in (blood, python)]
    for i, (a, b) in enumerate(zip(left['scores'], right['scores'], strict=True)):
        assert a == b, (i, a, b)
    assert left == right
    print('matching fields', len(left['scores']) * 4)


with TemporaryDirectory() as tmp:
    bench, data, blood, python = [Path(tmp, f) for f in ('q', 'a', 'blood', 'python')]
    commands = [bl + ['run', bench, data, blood], py + [bench, data, python]]
    bench.write_text(json.dumps(cases))
    data.write_text(json.dumps(answers))
    for cmd in commands:
        timed(cmd)
    check()
    original = Path(tmp, 'original')
    original.write_bytes(blood.read_bytes())
    answers[1]['output'] = 'wrong'
    answers[0]['latency_ms'] = 100
    data.write_text(json.dumps(answers))
    for cmd in commands:
        timed(cmd)
    check()
    delta = subprocess.check_output(bl + ['compare', original, blood], text=True)
    assert delta.startswith('mixed\n') and 'accuracy regression high' in delta
    assert 'latency_ms improvement high' in delta
    data.write_text('[]')
    timed(commands[0], 1)
    for path, rows in [(bench, cases), (data, answers)]:
        path.write_text(json.dumps([dict(rows[i % len(rows)], id=str(i+1))
                                    for i in range(20000)]))
    print('bytes', bench.stat().st_size, data.stat().st_size)
    for label, pair, codes in [('startup', [bl, py], [1, 0]),
                               ('20k', commands, [0, 0])]:
        samples = [[], []]
        for iteration in range(5):
            for i in ([0, 1] if iteration % 2 == 0 else [1, 0]):
                samples[i].append(round(timed(pair[i], codes[i]), 2))
        print(label, 'ms Blood/Python', samples, list(map(median, samples)))
    check()

for label, files in [('Blood', [*[p for p in Path('.').glob('*.blood') if p.is_file()], Path('post.sh')]),
                     ('Python', list((ref / 'evalbench').rglob('*.py'))),
                     ('calculators', [ref / 'evalbench/metrics/calculators.py'])]:
    print(label, 'lines', sum(len(p.read_bytes().splitlines()) for p in files),
          'bytes', sum(p.stat().st_size for p in files))
print('binary bytes', Path('evalbench').stat().st_size)
