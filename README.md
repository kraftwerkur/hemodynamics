# Evalbench in Blood

A small offline evaluator for ordered JSON arrays. With Blood 0.0.21 and
its isolated bl wrapper on PATH, run these commands from this directory.

    bl check && bl test && bl build
    ./evalbench run examples/bench.json examples/answers.json first.json
    ./evalbench show first.json
    ./evalbench html first.json results.html

Open results.html locally. Use new output filenames since writes replace files.
Each benchmark row has id, question, metric and expected. IDs must be unique,
nonempty strings in identical order in both files. Each answer has id, output,
latency_ms, tokens and cost (USD). Use null for unknown measurements.

Exact (exact) and accuracy trim and lowercase. Keyword (keyword) averages
case-insensitive substring hits for terms separated by |. Empty expectations,
judge, regex and other unsupported rules are unscored. The installed distribution
documents regex as a separate package but does not include it. Scores in the
run file use the original defaults of 1000 ms, 4000 tokens and USD 0.10.
Quality averages scored cases. Only accuracy rows feed accuracy comparison.
A missing resource measurement makes its run mean unknown.

## Optional live run

Use a trusted, keyless OpenAI-compatible chat completions endpoint. Set MODEL
and URL to the model ID and full endpoint. The isolated compiler has no network.
Blood formats requests and reads replies. The shell helper only sends them
sequentially with curl and records elapsed seconds. It sends the questions
to the selected endpoint. Keep replies in order. No price is inferred.

    ./evalbench requests examples/bench.json "$MODEL" > requests.jsonl &&
    ./post.sh "$URL" < requests.jsonl > raw.json &&
    ./evalbench replies examples/bench.json raw.json > answers.json &&
    ./evalbench run examples/bench.json answers.json second.json &&
    ./evalbench compare first.json second.json

Compare uses relative changes in raw means. Thresholds are 5% for accuracy,
10% for latency, 15% for tokens and 20% for cost. Higher accuracy is better.
Severity rises at 1.5 and 2 times the threshold. Unknown or nonpositive
baselines do not yield a percentage.

## Reproduce the checks

Set REF to an EvalBench checkout at 3827c0a with its existing uv environment.

    uv run --offline --no-project "$REF/.venv/bin/python" proof/check.py "$REF"

The proof calls original Python calculators with in-memory case lookup,
including SQL query construction but no database I/O. It treats unavailable
judges and absent cost as null before calling calculators. It checks full
JSON outputs, changed answers, mismatched files and a mixed regression.
Five alternating process launches measure startup (usage vs imports) and
end-to-end read, score and save for 20,000 synthetic rows. Python includes
uv and ORM imports. This compares two workflows, not language speed.
Source counts include tests embedded in Blood and the curl helper, exclude
the proof harness, and count the full Python package and calculators separately.

No Telegram, webhooks, login storage, prompt editor or job queue.
