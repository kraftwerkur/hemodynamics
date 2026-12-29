"""Drive the original calculators with ordered fixtures, without a database."""
import asyncio
import json
import sys
from pathlib import Path
from types import SimpleNamespace

from evalbench.db import session
from evalbench.metrics import calculators as calc


class Fixture:
    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        pass

    async def execute(self, query):
        return self

    def scalar_one_or_none(self):
        return self.case


async def run(bench, answers, dest):
    cases = json.loads(Path(bench).read_text())
    rows = json.loads(Path(answers).read_text())
    db = Fixture()
    session.AsyncSessionLocal = lambda: db
    metrics = dict(exact=calc.ExactMatchCalculator(),
                   accuracy=calc.AccuracyCalculator(),
                   keyword=calc.KeywordMatchCalculator())
    latency, tokens, cost = (calc.LatencyCalculator(), calc.TokenUsageCalculator(),
                             calc.CostCalculator())
    scores = []
    for q, a in zip(cases, rows, strict=True):
        assert a['id'] == q['id']
        expected = q['expected']
        db.case = SimpleNamespace(expected_output=expected, prompt_id=None,
                                  validation_rules={'expected_keywords': expected.split('|') if expected else []})
        r = SimpleNamespace(test_case_id=q['id'], output=a['output'],
                            latency_ms=a['latency_ms'], total_tokens=a['tokens'], cost=a['cost'])
        metric = metrics.get(q['metric'])
        scores.append(dict(quality=await metric.get_score(r) if metric else None,
                           latency=latency.get_score(r) if r.latency_ms is not None else None,
                           tokens=tokens.get_score(r) if r.total_tokens is not None else None,
                           cost=cost.get_score(r) if r.cost is not None else None))
    Path(dest).write_text(json.dumps(dict(cases=cases, answers=rows, scores=scores),
                                     separators=(',', ':')))


if len(sys.argv) > 1:
    asyncio.run(run(*sys.argv[1:]))
