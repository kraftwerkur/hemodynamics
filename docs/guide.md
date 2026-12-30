# Hemodynamics guide

Run every command from the repository root.

## Replay another run

    ./hd import results.csv run.json
    ./hd --replay run.json
    ./hd --replay run.json --phone

The importer reads the report CSV columns model, category, case, score,
seconds, question, reference and answer. Include the version in the model
name or the optional model_version column. Each combination of model, case and
positive ask number must be unique. The optional ask column defaults to 1.
Reserve the suffix " #N" for repeats. Keep case IDs, prompts and references consistent across models.
Rows are in completion order within a model. The replay uses the union of
recorded case IDs. A missing reply shows as a dash and never
counts as a failure. Questions missing from every row cannot be inferred.

## Command center

Each row shows the same 48 seconds. Beat height is linear in wall time,
capped at eight seconds. Open a beat for the full time. A cream spike means
right, a downward red spike means wrong and two amber steps mean a format
miss. A white pin marks a judged explanation. The wide legend shows Judged
when the recording contains one. A grey cross marks a failed call and
a hollow circle marks an unscored reply. Only PASS and MISS
enter the score. Errors include misses, failed calls and timeouts. The small
oscillation between beats shows activity. It does not measure token flow.

The header identifies the most recently started question. Calls include
pending requests. Output and list-value totals cover completed calls only.
A missing measurement makes that total unknown. The per-row rate is the
last completed output token count divided by the full request duration in
seconds. Neither CLI supplies timed token counts to this recorder. The URL
adapter requests buffered replies. Input includes client instructions and
is unsuitable for comparing clients. A dated list estimate is a reference
value, never a subscription charge. The simulation alone uses fictional prices.

Press Space or P to pause, resume or replay. Drag the bottom timeline.
Click a beat or press Enter to inspect. Left and Right change questions,
the wheel or Up and Down scroll, and Escape closes the panel or the window.
Select the errors column to switch to slowest reply. Add `--phone` for the
narrow layout. Use `--at-40` to pause at 40 seconds.

## Install and run

Follow the [clean build instructions](../README.md#build-from-a-clean-checkout).
Use `./hd` to open Precision 40 or `./hd --sample --phone` for a simulation.
Precision 40 uses cumulative client times per model, not an absolute timeline.
The bundled nine code-reading questions have summaries in place of source.
The original CSV check verifies the entire export digest before applying
the same display summaries.

## Window checks

    ./hd --audit
    ./hd --bench
    ./hd layouts
    ./hd --sample --captures
    ./hd --sample --captures --inspect
    ./hd --sample --phone --captures

The audit writes the exact final strip values. The benchmark renders 60
unpaced frames. Captures overwrite station.png, inspect.png or phone.png
under monitor/film/studio. The movie option writes 240 raw desktop frames.

    ./hd --sample --movie | ffmpeg -f rawvideo -pix_fmt bgra -s 1920x1080 -framerate 24 -i - -an -c:v libx264 -pix_fmt yuv420p demo.mp4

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

## Repeated asks

Run `./hd repeat results.csv next-run` to
count the Precision 40 schedule without opening a connection. Only after
approval, the explicit --approved-cli-run switch enables the configured
loopback CLI bridge. It uses three passes of the same prompts, scores strict
answers locally, leaves explanations ungraded and aborts at the first error.
Case ID and ask number are stored locally and never appended to prompts.
Repeats are separate answer screens with the same base ID. Import using

    ./hd import next-run/results.csv next-run/run.json next-run/prices.json
    ./hd --replay next-run/run.json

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

Build from the project root and use the original CSV export for the replay comparison.

    blood check
    blood test
    blood build evalbench.main -o evalbench
    ./hd proof
    ./hd check results.csv
    ./hd ladder run examples/schedule.json
    ./hd wire-check

The proof compares the four scoring fields against separate Blood arithmetic
on the examples, on a changed answer and latency, and on 20,000 synthetic
rows. It checks the mixed verdict and an encode/decode round trip.
The window checks cover one through eight models on desktop and phone.

Ladder previews a JSON schedule offline. Each session needs a unique ID,
model, prompt and arm (job or puzzle). Set positive integer limits as in
[the example](../examples/schedule.json). The total cap must allow one
call per session and cannot exceed the sum of turn budgets. Each puzzle
uses one turn. Missing and invalid schedules fail without sending anything.

Set one top-level `"effort":"high"` for the entire schedule. A session may
change it only in a schedule explicitly labeled `"comparison":"effort"`.
Report each level separately. Unsupported levels for known models fail
validation. The preview never dispatches a schedule.

The same effort word does not guarantee the same amount of thinking across
providers. Read the score alongside elapsed time and reported thinking tokens.
A dash or null means the measurement was unavailable. Supply `effort` and
`thinking_tokens` on imported trials, answers and CSV rows when available.

For all six connection checks use `--effort high`, the same input and a
300-second deadline. Both CLIs and the chat endpoint receive the same
instruction text. Codex uses developer instructions, Claude and the URL
use system instructions. Provider defaults for output limits, temperature,
verbosity and hidden instructions can differ because the clients lack
common controls. The Synthetic allowance check shares the 300 seconds.
Windows gets five extra seconds for launcher cleanup only.

Use `./hd ladder run --replay ROOT` with a private archive outside this repository.
It checks the sealed inputs, reconstructs each payload hash from action history, and compares standalone turns with completed
sessions. Submitted repairs are never executed. Job outcomes come from the
original action receipts. Optimization answers are graded again from the
original problem data. A deadline without an answer has no numeric score.
The quota adapters are unverified against live subscriptions.

    ./hd ladder self-test

This starts only copies of the evaluator as fake clients. It checks both
quota protocols, action recovery, timeouts, client failures, timing holds,
quota and total limits, changed inputs and interrupted claims. The live
quota reader accepts paths to the two subscription clients under the
separate `ladder limits` command. Live study dispatch remains disabled.

## Isolated repair submissions

Use a Linux x86-64 host with glibc, user namespaces, `/usr/bin/bwrap`
(bubblewrap) and `/usr/bin/prlimit` (util-linux). Set `HD_TOOLCHAIN` to the
absolute path of a trusted installation with `blood/blood`, `blood/std-store`,
`llvm/usr/bin/clang` and `llvm/usr/lib` below it. The runtime expects libc
and the x86-64 loader in `/usr/lib`. Run from the repository root.

    ./hd sandbox-check
    ./hd sandbox examples/isolation temp

`./hd sandbox SOURCE INPUT` takes a trusted directory containing only the
submission's public sources and passes INPUT as a single argument. The
directory may contain untrusted code. Only regular top-level Blood files
are copied, up to 256 KiB each and 1 MiB combined. Keep tests and answers
outside that directory. Treat the program's output as untrusted data.

Compilation and execution use separate network and filesystem namespaces,
a fresh temporary filesystem and an empty inherited environment. The
compiler sees read-only system files and toolchain. Execution gets only
the binary, loader, libc and temporary space. Each phase stops above
64 KiB of combined output. Build limits are 30 seconds elapsed, 25 CPU
seconds and 4 GiB of address space per process. Runtime limits are
2 seconds elapsed, 1 CPU second and 256 MiB of address space per process.
The sandbox check exercises a live loopback listener, a host-only file,
temporary storage, an infinite loop, memory pressure and excess output.

## Direct question

Use ./hd ask --client ABSOLUTE_PATH --model claude-haiku-5-5 QUESTION_FILE RECORD_DIR
to preview the question. Only a final --approved-cli-run enables one attempt.
Choose a new private record directory. Its creation claims the attempt even
on failure. Inspect result.json before taking further action. No automatic retries.
Rejected records include a fixed refusal_reason code without the raw reply.
For offline checks use `./hd ask-replay MODEL FILE EXPECTED_ANSWER`. It reads
a saved CLI reply and reports a match and thinking count without sending.

Input tokens include instructions and other text added by each command-line
client. Input totals across connections cannot be compared directly.
The HTTP bridge is separate and requires a compatible chat completions service
you supply. Set HD_UPSTREAM to a trusted numeric IP:port.

For Windows clients under WSL, build windows/main.blood as windows/clean.exe
using the Windows Blood toolchain. Set HD_WINDOWS_TEMP to a writable directory
on the Windows drive. Supply both paths in /mnt/c/... form. The launcher
applies a Windows environment allowlist and converts the client path.
Test with ./hd ask --version ABSOLUTE_PATH. Use ./hd ask-check for fakes.

Each result identifies its connector as `cli` or `url`. Both use the same
approval, claim, deadline and record rules. Neither requires the bridge.

    ./hd ask --url http://127.0.0.1:8080/v1 --model local-id question.txt local-record
    ./hd ask --url https://example.invalid/v1 --model hosted-id question.txt hosted-record --key-env SERVICE_TOKEN

Supply the base URL without /chat/completions. Plain HTTP is limited to
loopback. Use a trusted endpoint. Give only the environment variable name.
Omit --key-env to send no authorization header. Custom URLs have no allowance
meter and omit reasoning_effort unless --effort LEVEL is supplied. They
expect a non-streaming chat completion with the requested model ID. Missing
token counts remain null.

For built-in profiles the default effort is high. The model table in
providers.blood lists allowed values. Choose --effort LEVEL before approval.
The two subscription clients take absolute executable paths. For the metered Synthetic URL preset
use --client synthetic and one of the exact IDs below.

* hf:zai-org/GLM-4.7-Flash supports none, low, medium and high.
* hf:moonshotai/Kimi-K3.1-Pro supports low, high and max.

Synthetic reads SYNTHETIC_API_KEY only for an approved attempt. Blood feeds
the authorization header to /usr/bin/curl over stdin. The quota check and
single completion share a five-minute deadline. Missing quota data or less
than 20% weekly allowance remaining stops the attempt before completion.
A successful request records its accepted effort. Only effort_echoed=true
means the provider independently confirmed that value. A different reported
effort or model fails the attempt. An unreported model remains null.
