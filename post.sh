#!/usr/bin/env bash
# Read one request per line. Preserve response bodies and record elapsed seconds.
set -euo pipefail
url=$1
printf '['
sep=''
while IFS= read -r request; do
    printf '%s{"body":' "$sep"
    printf '%s' "$request" | curl -fsS --max-time 120 --proto '=http,https' \
        -H 'Content-Type: application/json' --data-binary @- \
        -w ',"seconds":%{time_total}}' "$url"
    sep=,
done
printf ']\n'
