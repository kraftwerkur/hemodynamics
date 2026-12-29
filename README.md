![Hemodynamics](docs/night-shift.svg)

# Hemodynamics

**AI model testing, written in Blood**

Night Shift replays Precision 40 in a native Linux window. Five models,
200 recorded replies. No API key, model service or network needed.

![Native software render of Night Shift](docs/demo.png)

[Replay at 40 seconds](docs/running.png) | [Phone-width layout](docs/narrow.png)

Press **P** to restart from the end or pause and resume the replay.
Use **Left / Right** or click **< / >** to inspect a question across all
models. Scroll for longer replies. **Esc** closes the window.
Use `./hd --phone` for a narrow desktop window with stacked panels.
Use `./hd --at-40` for a paused view at exactly 40 seconds. The screenshots
come from the native headless renderer using software Vulkan.
Lane numbers include only completed answers. A dash means no eligible
answer has finished. The race lists final totals throughout.

## Reading the monitor

- Each of the 40 slots is a question. A peak appears at the cumulative
  completion time. Its height scales with the square root of the recorded
  duration divided by 18.36 seconds, the longest response.
- Up means exact pass, down means miss. Comparison trims the ends and
  respects case. Extra prose fails a strict format check. Hollow points
  mark six explanations scored separately by judges. Judge scores use
  different judges and exclude unscored answers.
- Accuracy covers 34 exact checks. Median time includes all 40 answers.
  The race ranks the sum of 40 sequential request times, including CLI
  startup and excluding judging and the bridge. Original requests could
  overlap. Rank and totals show the final result throughout replay.
- Tokens and cost were not measured. [Optional recording format](docs/recording.md)
  covers future runs. The checked-in fixture preserves full prompts,
  references and replies. To audit it against the original export, run
  `uv run --offline --no-project monitor/check.py results.csv`.

## Install and run

Use Linux x86-64 with X11 or WSLg, bubblewrap, taskset, Liberation Sans and Mono fonts
and an existing offline Bloodshot 0.1.1 studio bundle. Set BLOODSHOT
to its root (containing blood, work, deps and wgpu), LLVM_ROOT to the
LLVM prefix containing bin/clang, and put the isolated Blood 0.0.21
bl wrapper on PATH. See [build pins](monitor/version.txt). The native ui
workspace is mounted read-only from the bundle. It is not vendored.

    bl test && bl build -o evalbench
    ./hd --build
    ./hd

The launcher uses isolated software Vulkan for the monitor, with Blood
0.0.23 for ui and 0.0.21 for scoring. On Debian and Ubuntu, hd may
already mean hexdump. Use ./hd from this directory to avoid a collision.

## Offline scoring

    ./hd run examples/bench.json examples/answers.json first.json
    ./hd show first.json
    ./hd html first.json results.html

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

    ./hd requests examples/bench.json "$MODEL" > requests.jsonl &&
    ./post.sh "$URL" < requests.jsonl > raw.json &&
    ./hd replies examples/bench.json raw.json > answers.json &&
    ./hd run examples/bench.json answers.json second.json &&
    ./hd compare first.json second.json

Compare uses relative changes in raw means. Thresholds are 5% for accuracy,
10% for latency, 15% for tokens and 20% for cost. Higher accuracy is better.
Severity rises at 1.5 and 2 times the threshold. Unknown or nonpositive
baselines do not yield a percentage.

## Reproduce the checks

From the project root, run the Blood tests, build the evaluator, then run the canned bridge test as a script.

    bl test
    bl build -o evalbench
    uv run --offline --no-project bridge/test_recording.py

Check every replay boundary against the original CSV with

    uv run --offline --no-project monitor/check.py results.csv


![Scoring times in milliseconds](docs/speed.svg)

[Five trials on the same Linux machine](docs/measurements.txt), median
milliseconds. Blood launches the evaluator binary directly. Evalbench
starts via uv and imports its database libraries. These are offline CLI
measurements. They exclude window startup and model inference.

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
