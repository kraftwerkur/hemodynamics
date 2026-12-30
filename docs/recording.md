# Optional attempt records

The Blood bridge forwards one approved request to a loopback service on port 18379.
It uses an HTTP/1.0 socket with connection close. Chunked replies are rejected. The replay never starts it. Use a fresh HD_RECORDS
file for each run (default observations.jsonl). Each line is one attempt.
Keep this file next to the scores. Use the model, ordered message hash
(SHA-256 of the sorted-key JSON array, UTF-8, non-ASCII preserved) and
occurrence order for repeated requests. The UUID identifies a single attempt.
The bridge does not join records into score files or infer retries from duplicate
questions. The repeat runner joins each reply to its observation UUID before writing CSV.

    ./hd observations observations.jsonl > attempts.json
    bl test

The adapter records requested model, returned model identifier in version
(which can itself be an alias), selected generation settings, elapsed ms,
HTTP status, error code, provider retries if reported and zero bridge retries.
Token counts include input, output, total and reported reasoning tokens.
Reasoning is part of output and is never priced twice. For a streamed response
first_word_ms is elapsed time to the first nonblank content fragment at the
bridge. For buffered JSON it requires explicit upstream first_word_ms.
The bridge still buffers before replying. Unknowns stay null.

Optional HD_PRICES points to a local JSON object keyed by exact returned
model identifier. Supply input_per_million and output_per_million in USD
plus an ISO date in date (YYYY-MM-DD) and url pointing to the public HTTPS price list. Keep the dated price file
with the run. Only supply standard flat rates, omitting any model where the
pricing basis is uncertain. The estimate is (input * input rate + output *
output rate) / 1,000,000. It excludes volume discounts and cache adjustments.
No rates ship here. No price or prompt is fetched by the recorder.

## Repeated asks

See [the guide](guide.md#repeated-asks) for the repeat command.

The importer reads input_tokens, output_tokens and version. It recomputes
each estimate using the supplied price snapshot (default bridge/prices.json,
empty until verified). A missing returned version stays unknown. For other
CSVs without a version column, use an exact identifier in model. Reported
cost_usd is never substituted for a dated list-price estimate. Token counts
may be absent even for successful CLI calls. The answer panel uses a dash
for an absent individual token count. Subscription usage is not an invoice.

## Conservative format annotations

Outer whitespace is ignored for strict comparison. A miss can earn the
format mark only if the entire last blank-line-separated paragraph is the
case-sensitive reference, optionally with one exact prefix (Answer:, Final
answer: or The answer is, each followed by one space), and optionally one
pair of straight quotes, single backticks, bold asterisks or a plain code
fence. No arithmetic, rounding, sign removal or substring search is used.
Question marks, explicit uncertainty or alternatives (or, either, maybe,
possibly, alternatively, options, unsure, guess), earlier standalone numbers
and earlier answer labels veto the mark. Candidate lists require a later
separate paragraph confirming the reference by equality before the last
paragraph. All other misses stay wrong. This is a narrow syntax check,
not a judgement of the reasoning. No judge calls are involved.

For a separately approved single attempt, `./hd proxy --approved-cli-run`
prints a temporary loopback URL, accepts one JSON POST with Content-Length,
records the response and exits. Run without the flag for an offline check.
