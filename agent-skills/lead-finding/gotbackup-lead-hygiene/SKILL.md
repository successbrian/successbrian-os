---
name: gotbackup-lead-hygiene
description: "Purge stale REMOVE_IDS from leads-found.md after cycle runs."
version: 1.0.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Got Backup Lead Hygiene

## Trigger
Use after any cycle run that writes to `leads-found.md`, when the file needs an integrity audit, or for **post-cycle enrichment verification** (confirm new leads transitioned from empty status to `enriched` in `people.people` — see `references/cycle1177-monitoring-pattern.md`). This is NOT the cycle run itself — it is the cleanup and verification layer that runs after.

## Core Problem This Solves
A cycle script’s `BLOCKLIST`/`REMOVE_IDS` only filters rows the script encounters during that run. It does **not** retroactively purge junk IDs that were deployed in prior cycles and are already sitting in `leads-found.md`. Result: the file accumulates stale bad rows even though the script “knows” they’re bad.

## Steps

1. **Run the cycle script exactly once.**
   Capture its `[found]` / `[verify]` / `[apply]` summary from stderr. Do not re-run to reread the summary — that double-applies leads.

2. **Audit for stale REMOVE_IDS.**
   Extract all IDs from `leads-found.md` with the flexible regex `\|+\s*(\d+)\s*\|\s*\*\*`.
   Intersect with the script’s `REMOVE_IDS` / `BLOCKLIST` sets.
   Any intersection = stale junk still deployed. These must be purged.

3. **Purge stale IDs.**
   Strip every row whose ID is in the stale set.
   Update header/footer counts to reflect the true delta.
   Re-sync `existing_ids.txt` from the remaining IDs.

4. **Run targeted verification.**
   Confirm:
   - Row count == unique IDs
   - Header NEW/TOTAL == Footer NEW/TOTAL
   - No REMOVE_IDS remain in the file
   - No non-lead lines outside header/footer
   - New cycle leads are present

5. **Update the cycle script’s blocklist.**
   If the audit found stale IDs that were not in the script’s blocklist, add them now so future cycles don’t re-surface them.

## Pitfalls

- **Script blocklist ≠ file state.** The script’s `BLOCKLIST` protects future runs only. Always audit the live file for stale IDs after any cycle that modifies blocklists.
- **REMOVE_IDS in the script are applied during rebuild, not retroactively.** The rebuild loop filters rows from the current file content, but only if the script is re-run. If you add IDs to `REMOVE_IDS` after a cycle has already written them, they stay in the file until the next cycle rebuild.
- **Row-count mismatches after manual purge.** When you strip rows outside the cycle script, manually adjust header/footer `NEW LEADS` and `TOTAL LEADS` counts to match reality. Do not leave stale counts.
- **`existing_ids.txt` must be re-synced after any structural change.** The cycle script overwrites it on its own run, but manual purges require a manual sync.
- **Name/email mismatch false negatives.** The `name_email_match()` helper can pass when an email contains a surname that matches a *different* person (e.g. `emmaandjesuslopez@yahoo.com` passes for “Emma Lopez” because “lopez” matches). When in doubt, query `WHERE lower(primary_email)='<email>'` across the whole DB; if the email maps to a different first_name in another row, blocklist it.

## Verification Checklist

```text
[ ] Row count == unique IDs
[ ] Header NEW == Footer NEW
[ ] Header TOTAL == Footer TOTAL
[ ] No REMOVE_IDS present in file
[ ] No non-lead lines outside header/footer
[ ] New cycle leads present
[ ] existing_ids.txt synced
[ ] Cycle script blocklist updated for any newly discovered bad IDs
```

**Cycle #1177 verification reference**: Post-cycle verification PASSED — 274 total IDs, all unique, header/footer counts consistent, 0 test/placeholder IDs in file. See `references/source-quality-analysis-1177.md` for full cycle analysis.

**Enrichment monitoring**: After any cycle, verify new leads' `status` field in `people.people` transitioned from empty to `enriched` within the monitoring window. Leads with `mirror_from: lead_scraper.oliabo_leads_backfill` and empty `status` are NOT yet enriched — check systemic blockers first (see `references/cycle1177-monitoring-pattern.md`).

## References
- `references/1027-blocklist-audit.md` — specific audit findings from Cycle #1027
- `references/cycle1177-monitoring-pattern.md` — post-cycle enrichment monitoring methodology (lead-hygiene cross-reference)

## Scripts
- `scripts/audit_remove_ids.py` — extract deployed IDs, intersect with script blocklists, report stale entries
