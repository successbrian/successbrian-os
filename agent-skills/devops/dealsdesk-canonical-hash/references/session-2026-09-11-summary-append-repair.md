# Sep 11, 2026 summary-append repair

A direct run processed 122 listings and passed script/DB verification, but the first summary append was malformed because the timestamp variable was validated but omitted from the `printf` argument list. The resulting final line began with ` - Backfill complete...` and had no timestamp.

Validated repair pattern:

1. Read the complete accumulating log and identify the exact malformed final line.
2. Do not append a duplicate.
3. Apply one exact-match targeted replacement that inserts a timezone-aware timestamp.
4. Re-read the file and validate the final nonblank line with a strict regex.
5. Assert the processed count and DB verdict match the run evidence, and assert the final raw byte is `0a`.

The durable command rule is:

```bash
ts=$(TZ=America/Chicago date '+%Y-%m-%d %H:%M:%S %Z')
[[ "$ts" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}\ [0-9]{2}:[0-9]{2}:[0-9]{2}\ [A-Z]{2,5}$ ]]
printf '\n%s - Backfill complete. %s listings processed. Exit code 0. DB verity: 0 unindexed, parsed_at %s|%s within 5 min.\n' \
  "$ts" "$processed" "$recent_count" "$max_parsed_at" >> backfill_run_summary.log
```

A successful shell exit status is not evidence that the entry is well formed; inspect raw bytes and parse the final entry after every append.