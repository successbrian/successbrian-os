---
name: safe-data-purge
description: Safely purge bulk files, extracting signal before discard.
version: 1.0.0
tags: [cleanup, retention, purge, fluff, files, cron, signal]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Safe Data Purge (extract-then-discard)

For safely cleaning up large volumes of files (logs, agent output, accumulated junk) while preserving any real signal buried in them.

## Core principle: extract-then-discard
Never purge a bulk of files on pattern alone. Before discarding, extract and MOVE any signal to safety, and REGISTER it somewhere tracked. Three extraction tiers (Brian, Sep 2026):
1. **Leads → extract immediately on discovery**, straight to the leads pipeline. Leads decay in value.
2. **Decisions/numbers/findings → extract within the retention window** (the "mining" window).
3. **Pure noise → purge after the window.**

## The cardinal mistake: flagging signal is not extracting it
If you identify a file worth keeping during a cleanup, MOVE it out of the purge-target namespace AND REGISTER it (registry table, docs dir, etc.) immediately. Do NOT just note it and leave it in place — a retention cron scoped by filename pattern (e.g. `raw-*`) will delete it once it crosses the age threshold. Real miss observed: 24 signal files were flagged but left under the junk prefix, on track to be purged ~10 days later.

## Triage by content, not by prefix
A filename prefix (`raw-*`, `tmp-*`, `log-*`) is a weak signal. A broken pipeline dumps real decisions/SOPs/directives under a junk-looking prefix, and genuine garbage hides under a real-looking name. Open a sample and classify by content (contains a lead? a decision? a real value?) before trusting the pattern. Also: a regex over the RAW JSON (metadata, timestamps) produces false positives — extract `pageContent`/body text first, then classify.

## Retention cron pattern (no_agent, silent-when-empty)
- Script finds files >N days old and moves them to a `_trash/` dir, then hard-deletes trash >M days.
- Silent (no stdout) when there's nothing to purge — so a no_agent cron doesn't spam.
- `--dry-run` flag to preview.
- Make target/trash dirs env-overridable (`DOCS_DIR="${DOCS_DIR:-/default}"`) for sandbox testing.
- Known-good copy-adaptable script: `templates/retention_purge.sh` (already has the touch-mtime and `-print -delete` fixes).

## Shell gotchas (verified)
- `find ... -delete | wc -l` ALWAYS returns 0 — `-delete` does not print to stdout. Use `-print -delete` for a real count.
- When moving files to a trash dir with a time-based self-clean (`-mtime +M -delete`), `touch` the moved files to NOW first. Otherwise they keep their old mtime and the self-clean deletes them on the same run — the "recoverable window" never existed.

## Verify before trusting a destructive script
Run an ad-hoc sandbox test (temp dir, backdated fixture files) asserting: old-moved, young-kept, signal-kept, silent-when-empty, count-reported-accurately. The `touch`-mtime bug above was only caught this way. Shell scripts have no test framework — the ad-hoc fixture script IS the verification.

## "No intel here" is a claim you must EARN by reading, not by scanning
A narrow scan (regex for emails, a counter field like "intel processed") is NOT reading. To claim a corpus is empty you must extract the actual variable content — every company/entity value, every URL, every contact field — and LOOK at it. A 98%-garbage pattern still has a 2% signal tail, and that tail is where decisions and real data live. Brian corrected this explicitly (Sep 2026): "don't tell me there's no intel there, when you literally didn't check." The honest report is the evidence (extract all 25K "company" values and show they're `DOMCo`/`GradientBasedCo` code fragments + 0 contacts), not an assertion.

When you DID purge on pattern alone and now need to know if anything was lost: the deleted content may still be recoverable from the vector store's `text` column (LanceDB) — recover it first, then re-do the read. Full recipe: `references/lancedb-vector-recovery.md`.

## Pitfalls
- `str.lstrip("raw-")` strips a CHARACTER SET, not a prefix — `"raw-ai_appliance".lstrip("raw-")` → `"i_appliance"` (silently eats a leading `a`). Use `re.sub(r'^raw-', '', s)` for prefix removal.
- A purge that reclaims ~100MB is a COUNT/clutter win, not a disk win — set expectations on file count, not bytes.
- Two cron jobs can both be "healthy but silent" while producing nothing or garbage; check BOTH the scheduler state and the output yield before declaring a pipeline dead or alive.
