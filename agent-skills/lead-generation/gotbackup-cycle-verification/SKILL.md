---
name: gotbackup-cycle-verification
description: "Verify Got Backup heartbeat cycle scripts after changes."
version: 1.0.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


## Trigger
Use after modifying any `cycleNNN_find_apply.py` Got Backup heartbeat script, before declaring the cycle complete.

## Core Pattern
Run a small verification script that checks six things:
1. **Source-level**: cycle number updated in docstring and variable, no stale references to previous cycle
2. **Execution**: script runs clean (exit 0), produces expected candidate count, verification PASSED line present
3. **Output**: `leads-found.md` header matches cycle number, total count present and matches actual row count
4. **Registry**: `existing_ids.txt` is a superset of file IDs (may have extra legacy IDs from cleaned-up cycles)
5. **Integrity**: new lead IDs (from `cycleNNN_stdout.json`) present in output file, all IDs unique
6. **Sync**: `last_processed_id.txt` updated to max new ID if new leads were found

## Reusable Scripts
- **`scripts/verify_cycle.py`** — pre-run / end-to-end verification. Executes the cycle script and checks 6 invariants: cycle bump, execution, output totals, registry sync, backup presence, and new-lead insertion.
- **`scripts/verify_cycle_post.py`** — post-run lightweight check. Use AFTER the cycle script has already executed. Verifies syntax, cycle-bump consistency, header/footer totals, and uniqueness without re-running the cycle. Faster and side-effect-free.

## Marker Locations
- Current cycle scripts output all diagnostics and results to **stdout** via `print()`.
- Key stdout markers: `=== Got Backup Heartbeat — Cycle #N ===`, `Found N raw prospects`, `Total verified new prospects: N`, `✓ Verification PASSED`, `Header: Cycle #N, ... new leads, ... total`.
- No `[found]`/`[verify]`/`[apply]` markers are used — the old marker conventions are obsolete.
- Results JSON is written to `cycleNNN_stdout.json` as a side-effect file.

## Idempotency Note
Running the cycle script twice may yield different lead sets because the rolling `ORDER BY id DESC LIMIT 500` window shifts as DB state changes. Verification should accept total-lead growth, not exact counts.

**Post-fix cycle verification (Cycle #1177 pattern)**: After fixing a bug (e.g., empty `SQL_FREE_EMAIL_FILTER`), always run `scripts/verify_cycle_post.py` after the fixed cycle completes to confirm: header/footer totals match, all IDs are unique, and new leads are present. Cycle #1177 verification PASSED — 274 unique IDs, header/footer counts consistent, 10 new leads confirmed.

**Post-fix source quality check**: Structural verification (unique IDs, matching totals) does NOT confirm source quality. After a fix that restores lead flow, verify each source's pass rate: check how many candidates from each source survive name/email/duplicate checks. Cycle #1177 fix restored 10 leads from 4 sources, but 7 other sources (lslbc_la_contractors, six_state_scraper, atlanta_church_staff, npi_clovis, npi_visalia, npi_fresno_metro, fastexpert_realtor) produced ZERO — a separate upstream quality issue not caught by structural verification alone. See `references/source-quality-analysis-1177.md` and `references/cycle1177-post-fix-quality.md` in gotbackup-lead-operations for the audit pattern.

**Post-Fix Quality Collapse pattern**: A cycle can pass ALL structural checks while producing <3% viable leads. Detection: after any cycle returning leads from 0, calculate per-source pass rate. If >50% of sources have <5% pass rate, source-level remediation is needed (pause broken sources, redirect budget to healthy ones). See `references/cycle1177-post-fix-quality.md`.

> "Post-Cycle Source Quality Check" (Sep 19 2026 — hard pattern): After EVERY cycle — even when verification PASSED and leads were found — calculate per-source pass rate. A cycle can produce verified leads while most sources are completely dead. Cycle #1177 Sep 19: 3/771 = 0.4% overall, but ALL 3 verified leads came from one source (cslb_contractors). All other 8 active sources produced ZERO: fastexpert_realtor (0/29 = 100% duplicates), six_state_scraper (0/26 = 83% placeholders), lslbc_la_contractors (0/100), npi_atlanta (0/34), health-scout (0/100), npi_clovis (0/10), npi_visalia (0/19), npi_fresno_metro (0/3), fresno_search (0/94). Detection: after any cycle producing leads, if >50% of sources have <5% pass rate, source-level remediation is urgent regardless of overall yield. See `references/source-quality-analysis-1177.md` (full source-by-source audit), `references/cycle1177-post-fix-quality.md`, and `references/cycle1177-results-0918-run2.md`.

> **Automated source quality check**: For an automated per-source pass rate calculation, run `scripts/source-quality-check.py` in `gotbackup-source-quality` (data-pipeline category). It queries `people.people` and reports total/empty/free/occupation-empty counts per source with degradation flags. Use this AFTER structural verification (`verify_cycle_post.py`) PASSES but before declaring the cycle healthy — structural pass ≠ source quality pass.

#### Pre-Run Script Version Check

Before running any cycle script, verify the cron-runs version matches the latest fixes. Check:
1. **Identify the actual cron target**: read the `cron/jobs.json` config — the current cron job runs `python3 /home/agents/workspace/cycleNNNN_find_apply.py` (workspace version), NOT the gotbackup copy. The gotbackup version at `/home/successbrian/gotbackup-agent-output/` is a backup/fallback copy. Always check jobs.json to confirm the active path before assuming which version cron executes.
2. File modification time: compare `/home/successbrian/gotbackup-agent-output/cycleNNNN_find_apply.py` with `/home/agents/workspace/cycleNNNN_find_apply.py` — if the workspace version is newer, the cron version is stale
3. JUNK_DOMAINS count: count entries in each version — if they differ by 5+, the cron version is missing critical domains
4. **Python FREE_EMAIL_RE domain coverage**: compare `FREE_EMAIL_RE` regex across all script copies — domains present in gotbackup but missing in workspace (or vice versa) mean records pass one version's filter but fail the other. Cycle #1177: workspace missing `ymail`, `cox`, `rcn`. See `references/cycle1177-free-email-re-drift.md`
5. Key function presence: check that `name_email_match()`, extended SQL filter (`ymail`, `charter.net`), blocklist checks, and `has_name_fragment()`/`NICKNAMES` exist in the cron version
6. **`.gov` exception ordering**: verify the `.gov` name-fragment check runs BEFORE `local.isdigit()` in `is_bad_email()`. If `isdigit()` runs first, numeric local-part `.gov` emails (employee IDs like `2546@elpasotexas.gov`) are rejected before the exception can evaluate. See `references/gov-exception-ordering-pitfall.md`
7. After any fix (e.g., adding domains, restoring filters), sync to ALL three locations and verify with `ast.parse()` on each copy — `ast.parse()` is the authoritative check; a stale claim in DEEP_INVESTIGATION.md about a JUNK_DOMAINS indentation error in the workspace version was debunked by `ast.parse()` returning exit 0 (Sep 20, 2026)
8. **Database target**: the cycle script connects to `people_unified` (not `leads_db`). Verify the lead tables are in `people_unified.public.people` or the schema the script queries. `leads_db` is effectively empty — do not check it for lead data.

**Cron cadence check**: the current cron job runs every 15 minutes (`*/15 * * * *`). This is too aggressive for a data-quality pipeline that depends on source refresh cycles. If sources are refreshed hourly or daily, the cron should not run more frequently than the source refresh cadence. Otherwise you get repeated zero-yield cycles and wasted resources. Always verify the cron schedule matches source data availability.

## Pitfalls
- Do not hard-code expected totals in the verifier; read them from the file/registry dynamically.
- When patching cycle scripts across multiple file locations (workspace, scripts/, gotbackup-agent-output/), always verify ALL copies compile with `ast.parse()` — variant files may have pre-existing structural issues (e.g., indentation errors in try/finally blocks) that must be fixed before patching.
- `is_bad_email()` must accept `first` and `last` name params when using name-fragment exceptions; ensure call sites pass `first, last` and that `NICKNAMES`/`has_name_fragment()` exist in ALL file copies.
- See `references/gov-name-fragment-exception.md` for the Cycle #1177 `.gov` name-fragment exception fix pattern and multi-file patching checklist.
- **`.gov` name-fragment exception CAN BE INEFFECTIVE** — if `is_bad_email()` checks `local.isdigit()` BEFORE the `.gov` exception, ALL numeric local-part `.gov` emails (e.g., `2546@elpasotexas.gov`, `1864@elpasotexas.gov`) are rejected before the name-fragment check can evaluate them. The fix is deployed but inert for employee-ID-style government emails. See `references/gov-exception-ordering-pitfall.md` for details and fix options (reorder the check OR modify isdigit to allow name-matched numeric locals).
- **Python FREE_EMAIL_RE version drift** — workspace and gotbackup script versions can have DIFFERENT free-email domain lists in `FREE_EMAIL_RE`. Cycle #1177: workspace Python missing `ymail`, `cox`, `rcn` that gotbackup has. Records passing one version's filter fail the other. When verifying a fix, compare `FREE_EMAIL_RE` across all script copies, not just `SQL_FREE_EMAIL_FILTER`. Add missing domains to ALL copies.
- **Per-source pass rate ≠ overall yield** — a cycle can pass all structural checks while >50% of sources have <5% pass rate. Always calculate per-source pass rate after any cycle producing leads. See `references/source-quality-analysis-1177.md` for the audit pattern and `scripts/source-quality-check.py` for automated per-source reporting.
- Always run the verification script AFTER the cycle script, not before — it executes the cycle script internally.
- Clean up temp verification scripts after use; do not commit them to the cycle directory.
- The verifier must check `[apply]` in stdout, not stderr — the cycle script writes diagnostics to stderr and results to stdout.

### Integrity Cross-Check: Write-vs-Report Mismatch

After EVERY cycle, cross-check THREE sources of truth for lead count:
1. `cycleNNN_stdout.json` → `"new_leads"` field (what the script thinks it wrote)
2. Terminal stdout `Total verified new prospects: N` (what the script reported)
3. `leads-found.md` header `N NEW LEADS` (what the file contains)

**If these three disagree, the script has a write/count mismatch bug.** The JSON may show N leads inserted while terminal reports 0 verified, or the file header may differ from both. This was the Cycle #1177 Sep 18 pattern: JSON showed 1 new lead, terminal reported 0 verified, file header said 1 NEW LEADS. The script inserted a lead (stephanie.morales@umchealthsystem.com) but didn't count it in the verification output.

**Action**: If mismatch detected, flag for investigation. The write logic and count logic may have diverged (different code paths, race condition, or logic error). Do NOT trust the terminal count alone — the file may contain leads that were never "verified" by the script.

### Structural Verification ≠ Source Quality (Cycle #1177 Sep 18 Run 2)

`verify_cycle_post.py` checks structural integrity (unique IDs, matching totals, clean execution). It does NOT verify that sources produce viable leads. Cycle #1177 Sep 18 Run 2 is the definitive case: ALL structural checks would have PASSED (0 test/placeholder IDs, 0 duplicates, 1059 deployed IDs correctly excluded, counts consistent), yet the cycle produced 0/422 verified leads. The failure was NOT structural — it was data quality + a too-permissive SQL filter (present but only blocking `.com` free email, letting `.net/.org/.edu` employer/join-error domains through).

**After any 0/0 cycle that structurally PASSED verification**, check:
1. `SQL_FREE_EMAIL_FILTER` — is it blocking the RIGHT domains, not just non-empty? Compare SQL-layer filter against Python `FREE_EMAIL_RE` and `JUNK_DOMAINS` for coverage gaps
2. Per-source pass rate — if >50% sources have <5% pass rate, source remediation is needed regardless of structural integrity
3. Same-day comparison — if a source passed earlier in the day but 0 today, assume contamination spike, not exhaustion
4. **Gate-by-gate diagnostic** — if SQL filter confirmed populated and gates rejecting 100%, follow the integrated gate diagnostic sequence (`.gov` exception ordering, JUNK_DOMAINS government over-rejection, Python FREE_EMAIL_RE drift). See `references/cycle1177-gate-diagnostic-sequence.md`

See `references/cycle1177-results-0918-run2.md` in gotbackup-lead-discovery for the full analysis.

### Historical Baseline Contamination (Cycle #1177)

**Never compare current yield to cycles older than ~2 weeks.** Cycles 1172-1174 each produced 10 verified leads, but those leads included `@slb.com` (Schlumberger), `@stellar.bank`, `@cox.net`, `@utmb.edu`, `@macrumors.com`, `@mcgavocknissan.com` — ALL now blocked by JUNK_DOMAINS. Historical "10 leads/cycle" is inflated; the baseline for CURRENT filters is Cycle #1177 (Sep 16), which produced 10 leads WITH current filters. When reporting performance, always state which filter version was active. See `references/historical-baseline-contamination.md` in gotbackup-source-quality.

**Sep 20, 2026 — corrections & new patterns:** Cycle #1177 Sep 20 produced 0/0 verified across 10 sources (same Sep 18 collapse pattern). Critical corrections: (1) cron runs the workspace version, NOT gotbackup — always check `cron/jobs.json` for the active path, (2) workspace version syntax error claim debunked by `ast.parse()` (exit 0), (3) cycle script connects to `people_unified`, not `leads_db` which is empty, (4) cron runs every 15 min — too aggressive for source refresh cadences, (5) `gotbackup_cycles` tracking table does not exist. See `references/cycle1177-sep20-findings.md` for full analysis.

### Three-Factor Convergence Pattern

Zero-yield events can have 3 simultaneous independent causes that compound: (1) source data degradation, (2) script version drift (missing domains/functions), (3) infrastructure failure (DeepSeek $0, MSV stalled). Any one alone might yield 1-2 leads; all three together produce 0. When investigating 0-yield, check all three — don't stop at finding one cause. Cycle #1177 had all three: cslb_contractors data degraded, gotbackup script had 67 vs 87 domains and missing name_email_match(), and DeepSeek was at $0. Fixing any one alone would not have restored yield.
