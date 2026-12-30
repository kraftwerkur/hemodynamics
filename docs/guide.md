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
recorded case IDs. A missing reply shows as "No recorded answer" and never
counts as a failure. Questions missing from every row cannot be inferred.

Up to eight models fit on desktop. The narrow layout uses four per page
above five models. Tab, Up/Down, the wheel or the arrows around the page
number change pages. All paged runs start with the best final
exact accuracy. Ties keep input order. Shortened labels keep the version
suffix and a number matching the full name in the scrollable answer list.

## Read the Precision 40 race

- Each completion fills another 1/40 of a vessel. All five clocks start together.
  The clocks add each model's request times, including CLI startup but excluding
  judging and the bridge. Original requests could overlap.
- Every peak represents one reply. Its amplitude above the baseline grows with
  the square root of response time relative to 18.36 seconds, the longest reply.
  An X marks a wrong answer. A ring marks a right answer in the wrong format.
  Both remain strict misses.
- Accuracy uses completed exact checks only (34 per model at the finish).
  A dash means none yet. Six explanations count toward distance but never
  toward exact accuracy. The answer panel identifies judged and unscored rows.
  Tokens and cost were not measured. See the [recording format](recording.md).

Press P or Space to pause, resume or replay. Click a peak or press Enter to
inspect a question across all five models. Left and Right step through questions.
Scroll or use Up and Down for long replies. Escape closes the answer, then the
window. The bottom controls work with the mouse.

## Reading the finish

[Desktop finish](final.png) | [Phone finish](final-phone.png)

Equal pass counts on identical scored question and ask IDs mean **Tied on
accuracy**. With three or more joint leaders the screen gives their count.
Equal rates on different sets are labelled separately. Only unequal scores
can produce **too close to call** or **clear lead**.

For two tied leaders, the speed comparison uses all completed replies,
including explanations, and requires identical sets of asks with no errors.
The lower median must also win every ask on at least 80% of distinct
questions, with at least five questions compared. Divide the slower displayed
median by the faster one and round to one decimal. Skip a ratio that rounds
to 1.0 or has a zero denominator. This describes the recorded run only.

Haiku and Astra both passed 34 of 34. Haiku was faster on 33 of the 34 strict questions and 38 of all 40.
Their medians were 1.68 and 3.87 seconds, respectively, giving 2.3x.

The large percentage is still strict passes divided by completed scored asks.
The smaller range weights questions equally, so its centre can differ from the
headline if repeat counts differ. A single ask gives information about question
mix only. The range describes variation across questions, assuming independent
questions. With fractional scores from repeated asks it is an approximation.

**Method.** Average strict results within each question, then give each
question equal weight in a 95% Wilson interval, using the number of distinct
scored questions as n and rounding the endpoints outward to whole percentages.
For the two highest strict scores, compare mean results on shared questions,
ignore ties and report a clear lead only if the strict leader wins more
questions and the exact two-sided sign test gives p below
0.05 divided by the number of model pairs, m(m-1)/2 for m models.

Time and estimated USD per correct divide all strict attempt seconds and
list-price estimates, including misses, by strict passes. Zero passes leaves
the ratios undefined. The star identifies the unique lowest unrounded cost
per correct only when every model has the same completed asks, no errors,
at least one pass and complete strict pricing. Open explanations are excluded.
See [recording and format rules](recording.md). Regenerate older imported
JSON from CSV for this version.

## Install and run

Use Linux x86-64 with X11 or WSLg on display :0, bubblewrap, taskset,
SDL2 and Cairo development files, Liberation Serif, Sans and Mono, and the
offline Bloodshot 0.1.1 bundle. Set BLOODSHOT to its root (blood, work and deps),
LLVM_ROOT to the LLVM prefix containing bin/clang and put the Blood
0.0.21 compiler (`blood`) on PATH. For the window toolchain see [build pins](../monitor/version.txt).

    blood test && blood build -o evalbench
    ./hd --build
    ./hd

Use ./hd --phone for a 600x1080 desktop window or ./hd --at-40 to start paused
at 40 seconds. On Debian and Ubuntu, hd may already mean hexdump. Use ./hd
from this directory to avoid a collision.

Blood 0.0.23 controls replay, layout, animation and interaction. A small C
binding exposes SDL2 events and Cairo drawing primitives. The original glass,
room, reflections and drop are pre-rendered PNG layers. Blood clips the liquid
layers to completed distance and draws live pulses, glints, misses and labels.
The evaluator stays on Blood 0.0.21. C++ is used only to generate the artwork and is not part of the app.

To rebuild every layout and the drop, run `tools/rebuild-art` with a C++17 compiler, pkg-config, Cairo and ImageMagick 7.

## Window checks

    (cd monitor && ./sandbox blood check && ./sandbox blood test)
    ./hd --audit && ./hd --phone --audit
    ./hd --bench && ./hd --phone --bench
    ./hd layouts

The audit renders each question at both scroll limits. The benchmark measures
300 unpaced window updates from Blood, excluding startup. Normal playback is
paced. These are application rates, not display refresh rates.
Run ./hd --captures to write PNGs under monitor/film/studio. The silent demo
cuts from a 4x replay starting at 42 seconds to question 23 at 110 seconds.

    ./hd --movie | ffmpeg -f rawvideo -pix_fmt bgra -s 1280x720 -framerate 30 -i - -an -c:v libx264 -pix_fmt yuv420p demo.mp4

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
rows. It checks the mixed verdict and an encode/decode round trip. The original
process timings in [measurements](measurements.txt) are historical. The new
proof does not launch the previous evaluator.

The CSV check verifies the original digest and compares all point data and
running statistics with the bundled replay. The window tests exercise 1 through 8
and 12 lanes on desktop and phone, including repeated-case verdicts.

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
Unknown, ? or null means unreported, never zero. Supply `effort` and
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
