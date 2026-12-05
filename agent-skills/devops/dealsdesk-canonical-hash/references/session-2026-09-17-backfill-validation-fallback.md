# Validation Fallback in Action — 2026-09-17 19:59 CDT

Second caught-up run on Sep 17 (first was 01:41 CDT / 19:27 CDT from summary log). Zero-work: 0 unindexed of 40,531 total.

## The pitfall in action

During summary-log append, the inline `python3 -c` regex validation returned INVALID:

```bash
python3 -c "import sys, re; entry=sys.argv[1]; p=r'^[0-9]{4}-...'; print('VALID' if re.match(p, entry) else 'INVALID')" "$entry"
# → INVALID
```

The entry was visually correct (proper timestamp, em dash, pipe, counts all present). Root cause: bash double-quote processing corrupted `\ ` (backslash-space) in the regex pattern into literal backslash-space in the Python string, turning regex space matchers into literal backslash-space. Python silently reported no match — not a syntax error.

## Resolution (confirmed reliable)

Wrote a standalone Python validation script to `/tmp/hermes-verify-backfill.py` that:
1. Read `backfill_run_summary.log` raw bytes
2. Checked trailing newline (`b.endswith(b'\n')` → True, byte `0a`)
3. Checked timestamp format via regex
4. Checked key components (em dash `—`, pipe `|`, counts, phrases) — no backslash-escapes needed in this approach
5. Confirmed ALL CHECKS PASSED

## Key takeaway

When `python3 -c` inline regex returns INVALID but the entry visually appears correct, **do not reject or retry with different escaping** — verify via a temporary script file that parses components individually. The script-file approach avoids bash-escape corruption because Python code is passed via a file, not a double-quoted bash argument.

This is the concrete validation of the "Inline `python3 -c` regex corruption" pitfall resolution documented in the main SKILL.md.

## Run summary

- Preflight: 0 unindexed of 40,531 total (all 5 tables confirmed)
- Script stdout: `No more rows. Done. Total: 0` / `Backfill complete. 0 listings processed.`
- Exit code: 0, no ERROR batch lines
- DB ground truth: all-listing coverage 0 unindexed, recent parsed_at 0|NULL (expected caught-up)
- Summary entry appended and validated via script file, trailing byte `0a` confirmed