# Optional attempt records

The local Python bridge forwards requests to a preconfigured loopback service.
It needs curl.exe on PATH. The replay never starts it. Use a fresh HD_RECORDS
file for each run (default observations.jsonl). Each line is one attempt.
Keep this file next to the scores. Use the model, ordered message hash
(SHA-256 of the sorted-key JSON array, UTF-8, non-ASCII preserved) and
occurrence order for repeated requests. The UUID identifies a single attempt.
The bridge does not join records into score files or infer retries from duplicate
questions. The viewer displays the original recording only.

    ./hd observations observations.jsonl > attempts.json
    uv run --offline --no-project bridge/test_recording.py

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
plus url pointing to the public HTTPS price list. Keep the dated price file
with the run. Only supply standard flat rates, omitting any model where the
pricing basis is uncertain. The estimate is (input ? input rate + output ?
output rate) / 1,000,000. It excludes volume discounts and cache adjustments.
No rates ship here. No price or prompt is fetched by the recorder.
