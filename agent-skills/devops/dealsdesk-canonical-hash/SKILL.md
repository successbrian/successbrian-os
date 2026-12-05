---
name: dealsdesk-canonical-hash
description: "Canonical hash backfill for DealsDesk marketplace_listings."
version: 1.21
author: Altair / SuccessBrianOS
tags: [dealsdesk, canonical-hash, backfill, marketplace-listings, indexing]
related_skills: [dealsdesk-ecosystem, dealsdesk-build-system]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# DealsDesk Canonical Hash Backfill

Backfills `listing_hash_index` for `marketplace_listings` that haven't been indexed yet.

## Script

**Path:** `/home/successbrian/collab/dealsdesk-canonical-hash/backfill.py`

## What It Does

1. Finds all `marketplace_listings` without a row in `listing_hash_index`
2. Parses each listing title through `title_parser + hash_core`
3. Upserts to `products`, `builds`, `build_components`, `listing_hash_index`
4. Processes in batches of 200, commits after each batch
5. Logs progress to stdout

**Schema note:** All target tables (`products`, `builds`, `build_components`, `listing_hash_index`) live in the `public` schema of `ecosystem_central`. These are NOT the same as `dealsdesk.builds` / `dealsdesk.build_items` managed by the `dealsdesk-build-system` skill — those are in a different schema. Do not conflate them.

## How to Run

```bash
cd /home/successbrian/collab/dealsdesk-canonical-hash
python3 backfill.py
```

## Important:** If the `scripts/` directory is missing (confirmed absent at runtime collab path as of Sep 19, 2026: all five bundled scripts — verify_backfill.sh, verify_backfill_cron.sh, verify_backfill_manual.sh, verify_summary_log.py, update_summary.sh — are bundled with the skill package but NOT deployed), skip the verification script entirely and proceed directly to the manual Pre-run Verification steps below. Do not wait for scripts that will not be found.

The bundled verification scripts are confirmed absent (Sep 5–19, 2026). When they are missing, run individual psql queries directly (via `terminal` + `psql -h localhost -U successbrian -d ecosystem_central`): table existence via `pg_tables`, unindexed count via LEFT JOIN, recent parsed_at activity via time-filtered SELECT. See `references/validation-bash-python-fallback.md` for the verification query pattern.

Run with **no LIMIT** — let it process everything new.

## Output Patterns\n\n- **Caught up:**\n  - `No more rows. Done. Total: 0`\n  - `Backfill complete. 0 listings processed.`\n- **Processing:** Progress lines per batch\n- **Exit code 0** = clean completion

## Logs

- The cron wrapper owns `backfill.log` and the timestamped `backfill_YYYYMMDD_HHMMSS.log` files. Do not redirect, tee, or overwrite them during a direct/manual run.
- For a direct/manual run, capture stdout from the execution result and verify the database directly. Update only `backfill_run_summary.log` using the manual-run convention below.
- Summary: `backfill_run_summary.log`

### Manual Run Update Convention

When running `backfill.py` directly (not via the cron wrapper), update `backfill_run_summary.log`
with a timestamped entry. The file's content is plain timestamped lines (no `N|content` numbering)
and it **is** terminated by a trailing newline (verified Sep 5, 18:36 CDT: final bytes `2e0a`,
and again Sep 10, 04:35 CDT: final byte `0a`), so use `printf '\n...'` (leading newline) rather
than `echo` or `patch` — the leading newline inserts the blank-line separator used between entries,
and `patch` will fail to match this file's format. (Prior Versions ≤1.1 stated the file "lacks a
trailing newline"; that was incorrect — corrected in Version 1.2.)

**Edge case (Sep 6, 2026):** If the file is missing its trailing newline (as observed before the
18:59 CDT run — final bytes were `292e` = `).` with no `\n`), use `printf '\n\n...'` (two leading
newlines): the first newline terminates the previous line, the second inserts the blank separator
line. This preserves the blank-line spacing convention.

### Safe trailing-newline probe

When validating the summary file, use a probe that checks the actual byte value, not a display
prefix or an accidentally escaped newline literal.

**Cron-safe single-line alternative (preferred in one-shot cron sessions):**
```bash
python3 -c "from pathlib import Path; b = Path('backfill_run_summary.log').read_bytes(); print('trailing_newline=', b.endswith(b'\n')); print('last_byte_hex=', b[-1:].hex() if b else 'empty')"
```

**Heredoc form (may be held for approval in cron mode — use the single-line alternative above):**
```bash
python3 - <<'PY'
from pathlib import Path
b = Path('backfill_run_summary.log').read_bytes()
print('trailing_newline=', b.endswith(b'\n'))
print('last_byte_hex=', b[-1:].hex() if b else 'empty')
PY
```

`read_file` adds display-only line numbers. In a shell heredoc, `b'\n'` is the newline byte;
`b'\\n'` is a backslash followed by `n` and will falsely report no trailing newline. Confirm the
raw final byte (`0a`) before deciding whether the edge-case two-newline append is needed.

**Confirmed Sep 17, 2026:** The heredoc probe was held for approval in one-shot cron mode.
The single-line `python3 -c` alternative ran without issue and produced identical output.
Always default to the single-line form in cron sessions; fall back to heredoc only in
interactive sessions where approval is not a blocker.

**Entry format** (codified from prior runs):

```bash
printf '\nYYYY-MM-DD HH:MM:SS CDT - Backfill complete. N listings processed. Exit code 0. System caught up — X unindexed of Y total. DB verity: 0 unindexed, parsed_at 0|NULL (caught-up state, expected).\n' >> backfill_run_summary.log
```

For a processing run (N > 0):

```bash
printf '\nYYYY-MM-DD HH:MM:SS CDT - Backfill complete. N listings processed. Exit code 0. DB verity: 0 unindexed, parsed_at COUNT|MAX within 5 min.\n' >> backfill_run_summary.log
```

## Pre-run Verification (recommended)

Before launching the backfill, confirm the system state so you don't waste a run:

**Note:** The verification scripts `scripts/verify_backfill.sh` and
`scripts/verify_backfill_manual.sh` may not be available in all
installations (both confirmed absent at the runtime collab path as of
Sep 18, 2026). If either exists and runs successfully, you can use it.
Otherwise, use the manual check steps below.

**Recommended:** If available, run the verification script for a one-pass check:
```bash
bash scripts/verify_backfill.sh
```
- Exit code 0 = caught up (no unindexed listings). You may skip the backfill, but running it is harmless and validates the caught-up state.
- Exit code 1 = unindexed listings remain. Proceed with the backfill.

**Manual check** (equivalent to what the script does):

1. Confirm the source and target tables exist in `ecosystem_central`:
   ```sql
   SELECT tablename FROM pg_tables WHERE schemaname='public'
     AND tablename IN ('marketplace_listings','listing_hash_index','products','builds','build_components')
   ORDER BY tablename;
   ```
   - **Expected:** all five table names returned. `marketplace_listings` is the source table and must be checked explicitly; checking only the four destination tables can let a missing source table pass preflight.
   - **Auth:** use `user=successbrian` (no password) — the `hermes` role does NOT exist on `ecosystem_central`. Use `psql -h localhost -U successbrian -d ecosystem_central`.
   - **Pitfall:** `psql -c "\dt products builds build_components"` silently ignores extra
     arguments — `\dt` accepts only a *single* pattern. Use `pg_tables` (or separate
     `\dt 'name'` calls) instead.

2. Count outstanding (unindexed) listings and total listings:
   ```sql
   SELECT
     (SELECT COUNT(*) FROM marketplace_listings ml
       LEFT JOIN listing_hash_index lhi ON ml.id = lhi.listing_id
       WHERE lhi.listing_id IS NULL AND ml.title IS NOT NULL) AS unindexed,
     (SELECT COUNT(*) FROM marketplace_listings)               AS total;
   ```
   - The `AND ml.title IS NOT NULL` filter excludes listings without titles, as these cannot be processed by the title parser + hash core system. Listings with NULL title are considered invalid data and are not eligible for backfilling.
   - If **unindexed = 0**, the system is already caught up. Running `backfill.py` will
     emit `No more rows. Done. Total: 0` and exit 0 — correct, not a failure. You may skip
     a redundant invocation, but a confirming run is harmless and validates the caught-up
     state via the script's own stdout + DB queries.
   - If **unindexed > 0**, proceed with the backfill.

## Verification

After run, check:
1. Script stdout shows `Backfill complete. N listings processed.` and exits 0
2. **DB ground truth:** query `ecosystem_central`:
   - `SELECT COUNT(*) FROM marketplace_listings ml LEFT JOIN listing_hash_index lhi ON ml.id = lhi.listing_id WHERE lhi.listing_id IS NULL` → should be 0
   - This verification query intentionally does NOT filter for `ml.title IS NOT NULL` because a truly caught-up state requires that ALL listings (including those with NULL title, if any exist) have corresponding hash index entries. If NULL title listings exist and lack hash index entries, they indicate data quality issues that may require separate handling.
   - `SELECT COUNT(*), MAX(parsed_at) FROM listing_hash_index WHERE parsed_at >= now() - interval '5 minutes'` → should reflect this run's activity. **Caught-up caveat:** when 0 listings were processed, this returns `0 |` (count 0, NULL max) — expected and correct, not a failure.
3. Wrapper logs (`backfill.log`, `backfill_run_summary.log`) are written by the cron wrapper, not the script itself — they may be stale from a previous cron run. Do **not** rely on them as the primary verification source when running the script directly.
4. When running manually, update `backfill_run_summary.log` using the [Manual Run Update Convention](#manual-run-update-convention) above.

## Direct-run evidence contract

For a direct/manual invocation, the run is not complete until both the script evidence and database ground truth pass:

1. Capture the script stdout from the execution result. Do not redirect or tee it into `backfill.log`; that file is owned by the cron wrapper.
2. Reject the run if stdout contains any `ERROR batch` line, even when the process exits 0 and prints a completion line. Do not append a success summary or report caught up in that case.
3. Verify the all-listing coverage query returns zero unindexed rows, including listings with NULL titles. Also query the count and maximum `parsed_at` within five minutes to prove this run wrote rows.
4. Append `backfill_run_summary.log` only after both checks pass. Probe the file's final byte first: if it is `0a`, use one leading newline; otherwise use two. Verify the trailing newline again after appending.
5. Keep the delivery report concise: processed count, exit status, DB coverage, and summary-log path. Use `[SILENT]` only for a zero-work run whose database verification also passes.

### Append-entry validation

The Sep 11 direct run exposed a real failure mode: a timestamp command substitution can become empty under the cron/terminal execution path even though the same `date` command works in a separate probe. A bare `[[ ... ]]` check plus `set -e` is not a sufficient guard; the append can still create a malformed line such as ` - Backfill complete...`.

Use a transaction-shaped append: capture the timestamp, explicitly reject an empty or malformed value before writing, build the complete entry in memory, validate the complete entry, then append exactly once. Do not rely on the append command's exit status as proof that the entry is valid.

```bash
ts=$(TZ=America/Chicago date '+%Y-%m-%d %H:%M:%S %Z')
if [[ -z "$ts" || ! "$ts" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}\ [0-9]{2}:[0-9]{2}:[0-9]{2}\ [A-Z]{2,5}$ ]]; then
  printf 'Refusing to append: invalid timestamp: %q\n' "$ts" >&2
  exit 1
fi
entry=$(printf '%s - Backfill complete. %s listings processed. Exit code 0. DB verity: 0 unindexed, parsed_at %s|%s within 5 min.' \
  "$ts" "$processed" "$recent_count" "$max_parsed_at")
if [[ ! "$entry" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}\ [0-9]{2}:[0-9]{2}:[0-9]{2}\ [A-Z]{2,5}\ -\ Backfill\ complete\.\ [0-9]+\ listings\ processed\.\ Exit\ code\ 0\.\ DB\ verity:\ 0\ unindexed,\ parsed_at\ [0-9]+\| ]]; then
  printf 'Refusing to append: invalid summary entry: %q\n' "$entry" >&2
  exit 1
fi
printf '\n%s\n' "$entry" >> backfill_run_summary.log
```

Use a real shell argument for every value; never leave `%s` without a value. For a zero-work run, use the caught-up entry format and still validate the timestamp and final entry.

### Caught-up format gotchas

- **Em dash in caught-up entry** – The caught-up entry format uses an em dash (`—`) between "caught up" and "X unindexed" (e.g., `System caught up — 0 unindexed of 40497 total`). The em dash must be included in any regex pattern that validates the entry; omitting it causes the validation to fail even though the entry is syntactically correct.

- **Pipe character in parsed_at** – The `parsed_at` field uses a pipe separator (`0|NULL`). In a bash regex character class, the pipe must be escaped as `\|` (or bracketed as `[|]`). Without escaping, the regex treats `|` as a literal alternation operator and fails to match.

- **Date format precision** – The timestamp uses `%H:%M:%S` (single `S` for seconds). A common mistake is `%H:%M:SS` (double `S`), which produces an invalid timestamp like `2026-09-11 10:08:SS CDT` and causes the validation to reject the entry.

- **Timezone offset format in parsed_at validation (Sep 18, 2026):** When building a Python regex to validate the full entry string including `parsed_at`, be careful with timezone offset patterns. PostgreSQL may return offsets as `-05` (no colon) rather than `+05:00` format. A regex like `[\d.\-T:]+(?:[+-]\d{2}:\d{2})?` will **silently reject** valid timestamps like `2026-09-18 18:38:38.961844-05` because the `(?:[+-]\d{2}:\d{2})?` group requires a colon in the offset. This failure is silent — Python reports no match, not a syntax error, and can waste multiple retries with different escaping. **Fix:** Use structural keyword validation (check for presence of key substrings like `Backfill complete.`, `Exit code 0.`, `DB verity:`, `parsed_at N|`) instead of a single comprehensive regex, or use a broad pattern like `.+\|.+` for the parsed_at value. See `references/hash-validation-offset-pitfall.md`.

**Bash regex + UTF-8 em dash pitfall (Sep 16, 2026):** Bash's `[[ "$entry" =~ ... ]]` cannot reliably match multi-byte UTF-8 characters like em dash (`—`, U+2014, 3 bytes: `0xE2 0x80 0x94`). In cron/terminal execution, the regex treats each byte separately, so `—` fails to match as a single character and the entire entry validation rejects a syntactically correct entry. **When bash regex validation fails on the em dash (or any multi-byte char), fall back to Python-based validation** — use `python3 -c` with `re.match()` on the entry string (UTF-8 handled natively) before appending. See `references/validation-bash-python-fallback.md`.

**Variable scoping pitfall (Sep 16, 2026):** When the entry string is constructed inside a Python `exec()` or heredoc block, the entry variable is NOT available in the enclosing bash scope for a subsequent `printf` append command. An empty `$entry` silently appends a blank line to the summary log. **Build the entry entirely in bash, validate with Python if needed, then append in the same shell context.** Never split entry construction and entry append across Python/bash boundaries.

**Python `%Z` produces wrong timezone (Sep 17, 2026):** Python's `datetime.strftime('%Z')` produced `UTC-05:00` instead of `CDT` in cron mode, producing a timestamp that fails the `[A-Z]{2,5}` regex validation. **Always generate the timestamp via `ts=$(TZ=America/Chicago date '+%Y-%m-%d %H:%M:%S %Z')` in bash first**, then pass it as a shell argument to Python for entry construction and validation. Never generate the timestamp inside Python using `%Z` in cron/terminal execution.

**Inline `python3 -c` regex corruption (Sep 17, 2026):** When the entry validation regex contains backslash-escape sequences (e.g. `\ ` for space matching in regex), bash double-quote processing corrupts them — `\ ` in the pattern becomes literal backslash-space in the Python string instead of a regex space matcher, causing validation to reject a syntactically correct entry. The failure is silent: Python reports no match, not a syntax error. **Use a temporary script file for ALL cron-mode entry validation** (e.g. `/tmp/hermes-verify-<name>.py` or a file in the working directory), run it, then delete it. Do not use inline `python3 -c` in cron mode — bash quoting corruption can affect even simple regexes, and retrying with different inline escaping keeps failing. When validation returns INVALID but the entry visually appears correct, verify via script file before rejecting. See `references/session-2026-09-17-backfill-validation-fallback.md`.

**Safe approach (validated Sep 16, 17, and 18, 2026):** Build entry in bash → validate timestamp with `[[ =~ ]]` (works for ASCII) → validate entry components via a **temporary Python script file** (handles UTF-8; completely sidesteps bash quoting corruption — see Inline `python3 -c` regex corruption below) → append in bash with `printf '\n%s\n' "$entry"`. See `references/validation-bash-python-fallback.md` for the exact command sequence. **In cron mode, always use the script file approach for entry validation, even when the regex appears simple** — bash double-quote processing is unpredictable and inline `python3 -c` has been observed silently corrupting regex patterns that then reject valid entries. The temp file approach eliminates this failure class entirely. See `references/session-2026-09-18-caught-up-run.md` for the validated command sequence.

**Original note retained for history:** The full regex transaction-shaped append with em dash and pipe characters was reported to work in terminal/cron execution with `[[ ! "$entry" =~ ... ]]` and `$entry` in double quotes (Sep 15 session reported potential fragility in double-quoted contexts — validate your entry before appending and reject empty timestamps explicitly). If the regex approach rejects a valid entry, use the Python-based fallback above.

- **Parenthetical text in entry regex (Sep 19, 2026):** The caught-up entry format wraps "caught-up state, expected" in parentheses: `(caught-up state, expected).`. When building a Python regex targeting this phrase, a pattern like `caught-up state, expected\.` silently fails because the closing `)` sits between `expected` and the terminal `.`. The regex must include `\)` before `\.` to match the actual format. This is NOT a bash-quoting issue — it's a structural mismatch between the pattern and the text being matched. **Fix:** Always inspect the exact entry format before writing validation regexes; when text is wrapped in parentheses, include `\)` at the correct position. See `references/hash-validation-parenthesis-pitfall.md`.

### Entry format (caught-up)

```bash
printf '\nYYYY-MM-DD HH:MM:SS CDT - Backfill complete. N listings processed. Exit code 0. System caught up — X unindexed of Y total. DB verity: 0 unindexed, parsed_at 0|NULL (caught-up state, expected).\n' >> backfill_run_summary.log
```

Both the em dash and the pipe character are preserved in the output; they must be accounted for in any validation regex. The date format `%H:%M:%S` ensures microsecond precision is not required but guarantees a consistent 24‑hour clock representation.

After appending, inspect the actual file content rather than trusting the shell command's exit status. Confirm that the new entry has a non-empty timestamp and timezone, the processed count matches the captured stdout, the DB verdict is present, and the file still ends in byte `0a`. Parse the final nonblank line with a strict regex and assert the timestamp, count, DB verdict, and trailing byte; a display-only line-number prefix is not part of the file. If the entry is malformed, do not append a duplicate; read the complete accumulating log, make one exact-match targeted correction, then re-read and verify the final entry and trailing newline. The normal append path remains the documented leading-newline `printf` convention; a targeted correction is only a repair for an entry already written incorrectly.

### Small-batch and concurrent-write handling

For a small nonzero run, preserve the same evidence contract as a large batch: capture the exact stdout, reject any `ERROR batch` line, verify all-listing coverage, and verify recent `parsed_at` activity. Do not assume the preflight eligible count will equal the processed count; new listings can arrive between preflight and execution. Record the post-run total and the actual processed count separately.

If the run is zero-work, the expected recent-activity result is `0 | NULL` (or `0|` in compact psql output); this is proof of no new writes, not a failed freshness check.

## Cron and Caught-Up Runs

When the user explicitly requests a run, execute `backfill.py` even if preflight finds zero eligible rows. A caught-up run is successful when stdout contains both `No more rows. Done. Total: 0` and `Backfill complete. 0 listings processed.`, and the process exits 0. Confirm the all-listing coverage query returns zero unindexed rows; a recent-activity query returning `0 | NULL` is expected in this state, not a failure.

For cron delivery, distinguish “new work processed” from “verified caught up.” If the job's delivery policy says to suppress genuinely empty reports, return `[SILENT]` only after the zero-work result and DB verification both succeed. Otherwise, send a brief caught-up report. Never redirect direct-run stdout into the wrapper-owned `backfill.log`; append the manual summary entry with the documented leading-newline `printf` convention.

### Explicit zero-work run checklist

1. Treat the exact caught-up stdout pair plus exit code 0 as the script evidence; do not infer failure merely because no batch lines appeared.
2. Verify coverage against **all** `marketplace_listings`, including NULL-title rows. The preflight eligible count and the post-run all-listing coverage count answer different questions.
3. For a zero-work run, expect `parsed_recent=0` and `max_parsed_at=NULL` within the five-minute window; this is proof of no new writes, not a failed freshness check.
4. If the user explicitly requested the run, append the zero-work entry to `backfill_run_summary.log` after DB verification, even though delivery may be suppressed. `[SILENT]` suppresses delivery only; it does not replace execution, verification, or logging.
5. Record the post-run total in the summary entry, because the total can change between preflight and completion.

### Verified caught-up run pattern (Sep 20, 2026)

This session validated the full zero-work path end-to-end: preflight found 0 unindexed of 40,542 total, the script emitted the exact caught-up stdout pair (`No more rows. Done. Total: 0` + `Backfill complete. 0 listings processed.`) with exit code 0, all-listing DB coverage returned 0 unindexed, the 5-minute `parsed_at` query returned `0 | NULL` (expected for caught-up state), and the summary log entry was appended with trailing byte `0a`. This confirms that a caught-up run is a successful no-op, not a failure — the key is to verify DB ground truth and append the summary log even when delivery is suppressed with `[SILENT]`.

## Pitfalls

- **Batch errors are currently reported as a false success.** `process_batch()` catches an exception, prints `ERROR batch N: ...`, rolls back, and breaks; `run()` then still prints `Backfill complete. ...` and exits 0. Therefore, exit code 0 and the completion line are **not sufficient**. Treat any `ERROR batch` line in stdout as a failed run: do not append a success summary, do not report caught up, and do not return `[SILENT]`. Record the real error and stop without blindly retrying.
- If the script exits non-zero, log the error and stop — don't retry blindly

- **Direct run log interference:** When running `backfill.py` directly (not via the cron wrapper), do **not** redirect or tee output to `backfill.log`. This file is maintained exclusively by the cron wrapper script. Overwriting it will interfere with wrapper logging and may cause loss of wrapper-run data. The `backfill_run_summary.log` file **should** be updated using the [Manual Run Update Convention](#manual-run-update-convention), but do not use tools like `patch` to modify it - follow the prescribed `printf` method exactly.
- **PostgreSQL auth pitfall:** The `hermes` role does NOT exist on `ecosystem_central`. Using `PGPASSWORD=hermes psql -h localhost -U hermes -d ecosystem_central` fails with `FATAL: role "hermes" does not exist`. The script's own `DBCONN` uses `user=successbrian` (no password). Always use `psql -h localhost -U successbrian -d ecosystem_central` for CLI queries.
- **read_file line-number display vs. raw content:** `read_file` prepends its own `N|` line-number prefix to every line shown; that prefix is display-only and is NOT part of the file content. `backfill_run_summary.log` does **not** use numbered `N|content` lines — its content is plain timestamped text (verified Sep 5, 18:36 CDT via `cat -A` + `xxd` tail: lines are bare `YYYY-MM-DD HH:MM:SS CDT - Backfill complete…` with no embedded `N|` prefix, so `read_file` shows `N|YYYY-MM-DD…`, not `N|N|content`). This pitfall's original premise (a doubling artifact) does not actually manifest; confirm raw bytes with `cat -A` or `xxd` rather than trusting the described format. NOTE: prior Versions ≤1.1 referenced this as a real `N|N|content` doubling bug — ignore that; it was an erroneous premise corrected in Version 1.2.
- **Freshness-check ambiguity:** the 5-minute `parsed_at` query (Verification #2) returns no rows with a NULL maximum when nothing was processed (caught up). With `psql -A -t -c` / `-Atc`, PostgreSQL renders that NULL as an empty field, so the observed output can be `0|` rather than the human-readable `0 | NULL`. Treat either form as the expected caught-up result, not a broken query. Cross-check via the unindexed-count query (Pre-run #2), which must be 0. For a literal NULL in output, use `psql -P null='NULL'` or select `COALESCE(MAX(parsed_at)::text, 'NULL')`.
- **psql `\dt` multi-arg quirk:** `\dt name1 name2 ...` silently drops all but the first pattern; use `pg_tables` or separate `\dt 'name'` calls to confirm table existence (see Pre-run Verification #1).
- Long runs may exceed 600s foreground timeout. **Autonomous/cron-runner note:** in one-shot cron sessions `notify_on_complete` is unsupported on background processes (returns `notify_unsupported`), so launch with `background=true` then reap with `process(action='wait', session_id=...)`. The `wait` timeout is clamped to ~180s, so for batches that take longer, fall back to `process(action='poll')` in a loop. Foreground calls are hard-capped at 600s.
- Wrapper log ownership: `backfill.log` and the timestamped `backfill_YYYYMMDD_HHMMSS.log` files are exclusively wrapper-owned. `backfill_run_summary.log` is an append-only shared run record: the cron wrapper may append to it, and a direct run must append its own entry using the manual convention. Treat all log contents as potentially stale; verify with DB queries and the script's own stdout.
- **Summary log append convention:** `backfill_run_summary.log` does **not** use numbered `N|content` lines (content is plain timestamped text) and **does** end with a trailing newline (verified Sep 5, 2026 via `xxd` tail: final bytes `2e0a` = `.\n`). For a normal run, do **not** use `patch` to append; use the prescribed `printf '\n...'` convention. If an entry was already written incorrectly, first read the complete accumulating log, then use one exact-match targeted correction as a repair and re-verify the final entry and byte `0a`. The append rule and the repair exception are distinct. Prior Versions ≤1.1 called this "append without trailing newline" — that premise was wrong; corrected in Version 1.2.
- **execute_code cron mode restriction:** In one-shot cron sessions, the `execute_code` tool blocks subprocess calls (including Python heredocs, subprocess.run, and psql via Python). Pre-run verification SQL must be run directly via `terminal` + `psql -h localhost -U successbrian -d ecosystem_central`. Do not attempt DB queries through `execute_code` in cron mode — it will be silently blocked without useful feedback. This is a session-level constraint, not a transient error.
- **terminal cron mode constraints:** In one-shot cron sessions, the `terminal` tool may also hold heredocs (`python3 << 'PYEOF'`) and complex `bash -c '...'` scripts for approval. When that happens, fall back to single-line commands that work without approval: byte probes via `python3 -c "from pathlib import Path; ..."` (single line, double-quoted), file appends via `printf '\n%s\n' "content" >> file`, and DB queries via `psql -h localhost -U successbrian -d ecosystem_central -c "SQL"`. Avoid multi-line heredocs and compound `bash -c` scripts in cron mode — use one-line equivalents instead.
- **Compound-command timestamp capture failure (Sep 18, 2026):** In cron mode, `ts=$(TZ=America/Chicago date '+%Y-%m-%d %H:%M:%S %Z')` embedded in a `&&` compound command can silently produce an empty value, even though the same `date` command works when run as a standalone terminal command. Worse, a subsequent `[[ -z "$ts" || ! "$ts" =~ ... ]]` guard can incorrectly report VALID on the empty string under certain execution paths. **Defense:** generate the timestamp as a SEPARATE terminal command first, then use the captured value in subsequent commands. Alternatively, hardcode the value from a known-good source or use `python3 -c "from datetime import datetime; print(datetime.now().strftime('%Y-%m-%d %H:%M:%S %Z'))"` as a cross-check. Always echo `$ts` and visually confirm non-empty content before proceeding. See `references/session-2026-09-18-canonical-hash.md`.
- **`$(...)` inside printf format string (Sep 20, 2026):** Putting command substitution inside the *format string argument* of `printf` — e.g., `printf '\n$(date ...) - Backfill...\n' >> file` — does NOT expand; the literal `$(...)` text is printed instead, producing a malformed line. The `$(...)` must either be evaluated first into a variable (`ts=$(...)`) or the entire entry must be built in a separate variable and passed as a shell argument (`printf '\n%s\n' "$entry"`). **Never embed `$(...)` directly inside the printf format string.** See `references/session-2026-09-20-zero-work.md`.
*** End Patch

## Verification Script

For a single-command ground-truth check (tables exist, unindexed count, recent
`parsed_at` activity, final verdict), run:

```bash
bash scripts/verify_backfill.sh
```

This bundles the Pre-run Verification and Verification queries into one pass so a
backfill session doesn't re-derive the query sequence each time. Exit code 0 =
caught up, exit code 1 = unindexed listings remain.

**Cron-safe alternative:** If `scripts/verify_backfill_cron.sh` is unavailable at the
runtime path, use `scripts/verify_backfill_cron.sh` (works in one-shot cron
mode — no heredocs, no execute_code, single-line commands only).

**Manual fallback (always available):** If bundled scripts are absent at the
runtime collab path, run:
```bash
bash scripts/verify_backfill_manual.sh
```
This consolidates all 5 table checks, the all-listing unindexed count, and
recent parsed_at activity into a single pass. Accepts optional args:
`[DB_HOST] [DB_USER] [DB_NAME]` (defaults: localhost/successbrian/ecosystem_central).
Exit 0 = caught up, exit 1 = unindexed listings remain. Works in one-shot cron
mode (no heredocs, no execute_code). **This is the recommended verification path
when bundled scripts are absent** — do not hand-type psql queries; use this script.

**Confirmed absent (Sep 5–19, 2026):** All five bundled scripts —
`verify_backfill.sh`, `verify_backfill_cron.sh`, `verify_summary_log.py`,
`verify_backfill_manual.sh`, AND `update_summary.sh` — are absent at the
runtime collab path (`/home/successbrian/collab/dealsdesk-canonical-hash/scripts/`)
as of Sep 19, 2026. All are bundled with the skill package but not deployed.
When all five are absent, run individual `psql` verification queries directly
(via `terminal` + `psql -h localhost -U successbrian -d ecosystem_central`):
table existence via `pg_tables`, unindexed count via LEFT JOIN, recent
`parsed_at` activity via time-filtered SELECT. See
`references/validation-bash-python-fallback.md` for the verification query
pattern, `references/session-2026-09-18-canonical-hash.md` for a worked
example, and `references/scripts-absence-status.md` for the current
deployment state of all bundled scripts.

### Cron-safe Summary Log Updater (script)

A dedicated script `scripts/update_summary.sh` is bundled with the skill to
automate the manual summary-log update convention in cron mode. It handles:
1. Timestamp generation in bash (cron-safe, TZ=America/Chicago)
2. DB total count query via psql
3. Entry construction with UTF-8 em dash
4. Python structural validation (handles em dash, parentheses, pipe chars)
5. Conditional append with leading newline and trailing newline verification

Usage:
```bash
cd /home/successbrian/collab/dealsdesk-canonical-hash
bash scripts/update_summary.sh <processed_count>
```

This script replaces the manual multi-step validation/append sequence documented
in [Append-entry validation](#append-entry-validation) and is the recommended
path for cron sessions where inline `python3 -c` regex corruption and bash
UTF-8 regex pitfalls are concerns.

### Post-Run Summary Log Verification

After appending to `backfill_run_summary.log` (especially a manual run), validate
the entry format and file integrity manually using `python3 -c` with `pathlib`
(check trailing newline byte `0x0a`, entry format match, em dash/pipe presence,
absence of validation rejection lines). See `references/validation-bash-python-fallback.md`.
`scripts/verify_summary_log.py` and `scripts/update_summary.sh` are confirmed absent at the runtime collab path;
do not wait for them — use the manual validation approach documented in
[Append-entry Validation](#append-entry-validation).

## Related Files

- `scripts/verify_backfill.sh` — one-command verification (tables, coverage, recent activity, verdict); **confirmed absent** from runtime collab path as of Sep 19, 2026.
- `scripts/verify_backfill_cron.sh` — cron-safe single-command verification (no heredocs, no execute_code). **Confirmed absent** at runtime collab path as of Sep 19, 2026.
- `scripts/verify_backfill_manual.sh` — consolidated manual verification (absent from runtime collab path as of Sep 19, 2026). Bundles table checks, all-listing unindexed count, and recent parsed_at into one command. Use individual psql queries when absent. See `references/validation-bash-python-fallback.md`.
- `scripts/verify_summary_log.py` — post-run validation of last summary-log entry (format, trailing newline, pitfall chars). **Confirmed absent** at runtime collab path as of Sep 19, 2026. Use manual validation via `python3 -c` with `pathlib`. See `references/validation-bash-python-fallback.md`.
- `scripts/update_summary.sh` — cron-safe summary-log updater. **Confirmed absent** at runtime collab path as of Sep 19, 2026. Use manual validation/append sequence in [Append-entry Validation](#append-entry-validation).
- `references/validation-bash-python-fallback.md` — validated validation approaches for summary-log append (bash regex vs Python for UTF-8 chars)
- `references/scripts-absence-status.md` — deployment status of all bundled scripts (verify_backfill.sh, verify_backfill_cron.sh, verify_backfill_manual.sh, verify_summary_log.py, update_summary.sh) as of Sep 19, 2026
- `references/session-2026-09-18-canonical-hash.md` — Sep 18 caught-up run (2x): zero-work × 2, all verification scripts confirmed absent, validated temp-file Python entry validation approach, summary-log append
- `references/session-2026-09-18-processing-run.md` — Sep 18 processing run (3 listings, small-batch): full evidence contract, temp-file validation for entry with pipe char in parsed_at
- `references/session-2026-09-19-zero-work.md` — Sep 19 zero-work run: all 5 scripts absent at runtime; manual psql verification path validated; caught-up stdout pair + DB ground truth + summary-log append; write-back schema notes (agent_dreams no epoch, knowledge_bridge target_agent)
- `references/session-2026-09-16-direct-run.md` — Sep 16 direct run: Python-based entry validation in cron mode, comparison with earlier caught-up run
- `hash_core.py` — canonical hash logic
- `title_parser.py` — title parsing rules
- `SPEC.md` — full system spec
- `01_schema_migration.sql` — DB schema

## References

- `references/session-2026-09-11-direct-run.md` — validated direct-run evidence: preflight counts, exact stdout, DB ground truth, and summary-log byte verification.
- `references/session-2026-09-11-caught-up.md` — validated explicit zero-work run: caught-up stdout pair, zero eligible rows, all-listing coverage, expected `0|NULL` recent activity, and safe summary-log append.
- `references/verification.md` — session-confirmed DB ground-truth verification patterns and expected results *[Note: file missing as of Sep 2026]*
- `references/session-2026-09-05.md` — Sep 5 runs: cron caught-up runs (01:43 & 13:04 CDT, 0 listings each) plus a manual 18:35 CDT run (124 listings processed); DB auth (successbrian vs hermes role); summary-log file format empirically corrected to plain timestamped lines with a trailing newline (V1.2 correction — prior "N|content / read_file doubling / no trailing newline" premise was wrong)
- `references/session-2026-09-05-backfill.md` — Sep 5 afternoon session: confirmed scripts/verify_backfill.sh often missing, emphasized manual verification steps as authoritative method\n- `references/session-2026-09-06.md` — Sep 6 run: manual backfill processed 268 listings; confirmed manual verification steps essential when verification script missing; validated psql auth with user=successbrian; verified summary log append convention with leading newline
- `references/run-2026-09-06-1723.md` — Session notes for the 17:23 CDT caught‑run verification.
- `references/session-2026-09-06-1859.md` — Sep 6 18:59 CDT run: 1 listing processed from 1 unindexed of 39,942 total; verified post-run DB ground truth (0 unindexed, parsed_at count=1); confirmed summary log edge case (file missing trailing newline, used `printf '\n\n...'`); created brief run log `backfill_run_20260906_185944.log`
- `references/session-2026-09-08.md` — this session (2026-09-08): manual backfill processed 88 listings; confirmed DB ground truth (0 unindexed, parsed_at 88|2026-09-08 07:03:06 within 5 min); updated summary log with leading-newline convention; reinforced psql auth with user=successbrian; summary log format: plain timestamped lines with trailing newline, read_file adds its own N| display prefix
- `references/session-2026-09-10.md` — Sep 10 2026 run: preflight showed 1,260 unindexed of 39,943 total; backfill.py processed all 1,260 in 7 batches (+200×6, +60), exit 0, no ERROR batch lines; DB ground truth 0 unindexed, parsed_at 1260|2026-09-10 04:01:41.408704-05 within 5 min; summary log appended via leading-newline printf convention
- `references/session-2026-09-10-2158.md` — same-day small-batch validation: 3 eligible rows, one batch, exit 0, all-listing coverage 0, recent parsed_at 3 rows, and verified summary-log append
- `references/session-2026-09-11-summary-append-repair.md` — malformed timestamp-append repair: capture the exact failure mode, one-shot targeted correction, and strict final-entry validation.
- `references/session-2026-09-16-caught-up-run.md` — Sep 16 caught-up run: zero-work backfill, DB ground truth, summary-log append and repair, verification pattern.
- `references/session-2026-09-16-direct-run.md` — Sep 16 direct run (~10:28 CDT): explicit user request, zero-work, Python-based entry validation (bash heredoc held for approval), no repair needed.
- `references/session-2026-09-17-caught-up-run.md` — Sep 17 verified end-to-end caught-up run: explicit user request with 0 unindexed, script stdout pair, DB ground truth 0/NULL, single-line Python validation + printf append, trailing byte 0a confirmed.
- `references/validation-bash-python-fallback.md` — validated validation approaches: bash regex fails on UTF-8 em dash, Python-based fallback for entry validation in cron mode
- `references/session-2026-09-17-backfill-validation-fallback.md` — Sep 17 19:59 run: inline regex returned INVALID on correct entry, resolved via script-file validation
- `references/session-2026-09-18-canonical-hash.md` — Sep 18 caught-up run: compound-command timestamp failure in cron mode, temp-file validation, cleanup discipline
- `references/session-2026-09-18-canonical-hash-evening.md` — Sep 18 20:17 CDT caught-up run: clean zero-work execution, manual verification path in cron mode
- `references/hash-validation-offset-pitfall.md` — Python regex silently rejects parsed_at timestamps with colonless offsets (e.g. `-05`); use structural keyword validation instead
- `references/hash-validation-parenthesis-pitfall.md` — Python regex silently fails on parenthetical text like `(caught-up state, expected).`; closing `)` must be included before terminal `.` in pattern