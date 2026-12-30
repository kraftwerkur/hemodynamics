# Offline replacement evidence

These comparisons use the saved export, recorded outputs and the old
tests? expected values. No legacy runtime was started. Live transport,
process launch speed and source size are outside these comparisons.

| Former module | Blood entry | Same-input result before removal |
|---|---|---|
| bridge/pricing | estimate | 100 input and 50 output at 1 and 2 per million cost 0.0002. Missing dates give null. |
| bridge/proxy | decode_wire, first_content | Canned stream preserved byte for byte, HTTP 200, first nonblank content detected. |
| bridge/recording | observation, body_of | Empty usage stays null, 429 gives limited, stream gives 7, detailed usage gives 150 including 10 thinking. |
| bridge/repeat | repeat40 | Original 40 cases produce 600 planned calls. Canned three-ask records retain IDs and prices. |
| bridge/test_recording | parity tests | Both canned suites passed without a connection. |
| monitor/analysis_run | imported | All 200 stored points, 205 snapshots and five summaries matched, including 18 formatting misses. |
| monitor/import | csv, imported | Same CSV digest as the historical audit. Historical names applied only for comparison. |
| monitor/check | check_export | All five lanes compared with the bundled replay, including cumulative times and every prefix. |
| monitor/test_analysis | parity, layout | Threefold replication preserves ranges and verdicts. North vs East is a clear lead. |
| monitor/test_layout | layouts | 1 through 8 and 12 models passed desktop and phone. Optional image export was not tested. |
| proof/reference | reference | Original examples and altered examples matched all four fields per row. |
| proof/check | proof | Same historical matching field counts of 16, 16 and 80000. Mixed regression detected. |

The former CLI comparison cannot be timed again without launching the
retired runtime. The archived times are retained separately. The new
reference is an independent implementation of the published scoring rules.
The bridge now handles a single approved POST per listener, uses native
Blood sockets, and fails closed on chunked responses. Live compatibility
and exact first-content timing remain unverified.
