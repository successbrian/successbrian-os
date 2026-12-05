# Health Scout — Aug 19 Run #3 (Cron Session)

## Summary: 134 net-new people / 154 emails | full big-org contributor sweep

- **Date:** Aug 19, 2026
- **Method:** Full contributor-list sweep of big CGM orgs via `git clone --filter=blob:none --no-checkout` + `git log --all --format=%an|%ae` (zero GitHub core API). Plus insert of the ~10 Nightscout contributors flagged unmined by the Aug 18 run.
- **Prior state:** 748 people / 688 emails (health-scout source).
- **Result:** 154 inserted → 20 dup-person rows consolidated → **134 net-new people / 154 emails**. Final cumulative **882 people / 842 emails**.

## What was harvested

### 1. Nightscout contributors (10, pre-identified Aug 18)
Ingo Reitz, Jörg Schömer, Daniel Scrivano, Marcin Juraszek, Michael Kroes, Lennart Goedhart, Matthew Dawson, Jakob Sandberg, Daniel Cosby, Jakub Kuczys.

### 2. Big-org full contributor sweep (144 raw → deduped)
- `NightscoutFoundation/xDrip` → 61 raw contributors, 51 net-new
- `openaps/oref0` → 68 raw, 56 net-new
- `LoopKit/Loop` → 48 raw, 35 net-new
- `openaps/openaps` → 9 raw, 2 net-new

Notable finds: **John Costik** (Nightscout founder, `John_Costik@URMC.Rochester.edu` — was mis-split as "Costik, John" in git log, renamed), Dana Lewis (OpenAPS founder, `dmlewis@ua.edu`), Jason Calabrese, Pete Schwamb (merged into existing), Scott Leibrand (merged), James Matheson, Sarah King, Marion Barker, Nathan Racklyeft, Bharat Mediratta, Jamie Keene.

## Consolidation performed (multi-email authors → one person, N emails)
20 duplicate person rows removed by re-pointing emails via `UPDATE people.emails SET person_id=<keep>` then `DELETE people.people` of the orphaned row. 15 people ended with 2-3 emails each (correct state).

## Pitfalls (hard-won, this run)

### 1. `ALTER TABLE people.pipelines DROP CONSTRAINT pipelines_email_id_fkey` HANGS under load
The documented residual#19 workaround for deleting emails assumes a quiescent table. Under live enrichment-daemon load (dozens of concurrent INSERT/SELECT on people.emails/pipelines), the `ACCESS EXCLUSIVE` lock is never acquired — the ALTER sits in `active|Lock|relation` forever. **Do NOT attempt DDL on people.pipelines during production load.** My hung session had to be `pg_terminate_backend`'d.

### 2. Correct dedup path: re-point email (UPDATE), don't delete email
To merge duplicate person rows, `UPDATE people.emails SET person_id = <keep>` avoids the unindexed `pipelines.email_id` FK scan entirely (email_id is unchanged, so no pipeline check). Then `DELETE people.people` of the orphan is FAST (0.23s) because fresh people have no child rows and the person_id FKs are indexed (`idx_pipe_person`). A full 19-person consolidation ran in 1.25s.

### 3. `git log --format=%an|%ae` name artifacts to watch
- "Last, First" format → `Costik, John` (split wrong, rename to First Last).
- Corrupted export suffix → `Pete Schwambnexport` / `pete@schwamb.netnexport` (a `net` + `export` concat bug).
- Org accounts in log → "LoopKit Developer" `<dev@loopkit.org>` (org, not person — left in place, flagged).
- Project names as committers → "Crushing T1D" `<enduro8+crushingt1d@gmail.com>` (James Matheson's plus-address — merged).

## Remaining cleanup (deferred, low priority)
- `LoopKit Developer` (id 238241943, `dev@loopkit.org`) — org account row, 1 of 882. Needs email DELETE (blocked by the DROP-CONSTRAINT lock issue) or accept as-is.
- `pete@schwamb.netnexport` corrupted email now sits under Pete Schwamb (234911924) alongside his real `pete@schwamb.net`. Needs email-hygiene pass.
- Pre-existing Pete Schwamb duplicate (234911924 + 234986301) from prior runs — not touched this run.

## Next-run recommendation
- Nightscout contributor list is now FULLY mined. xDrip/oref0/Loop/openaps full lists are now mined.
- Remaining big CGM orgs NOT yet swept for full contributor lists: **Tidepool** (was "saturated" via org-members API, but full `git log` sweep may surface non-org contributors), **AndroidAPS**, **iAPS/FreeAPS**, **OmniCore**.
- The `git clone --filter=blob:none` + `git log --all` approach is the highest-yield remaining angle — apply it to those orgs next run.
