# Health Scout — Aug 19 Run #4 (Remaining-Org Sweep)

## Summary: 121 net-new people / 140 emails | Tidepool + AndroidAPS + iAPS/FreeAPS + OmniCore

- **Date:** Aug 19, 2026 (cron)
- **Method:** `git clone --filter=blob:none --no-checkout` + `git log --all --format=%an|%ae` full contributor sweep of the 4 remaining big CGM orgs flagged by run #3. Zero GitHub core API.
- **Prior state:** 882 people / 842 emails (health-scout source).
- **Raw result:** 142 inserted → 19 dup-person consolidated + 2 bad rows deleted → **121 net-new people / 140 emails**. Final cumulative **1003 people / 982 emails**.

## Org/repos swept (net-new)

| Repo | Raw | Net-new |
|------|-----|---------|
| `tidepool-org/blip` | 40 | 28 |
| `tidepool-org/platform` | 23 | 11 |
| `tidepool-org/uploader` | 39 | 15 |
| `nightscout/AndroidAPS` | 85 | 68 |
| `Artificial-Pancreas/iAPS` | 27 | 18 |
| `ivalkou/FreeAPS` | 7 | 1 |
| `winemug/OmniCore` | 2 | 1 |

Notable finds: Bill/William Zeller + Derrick Burns + Kent Quirk + Jamie Bate (Tidepool core), ~68 AndroidAPS committers (the biggest single pool), Ivan Valkou (FreeAPS X author), Vasiliy Usov, Marc G. Fournier (hub.org), Lennart Goedhart + Jakob Sandberg (cross-run, merged into existing rows).

## Repo-name verification (git ls-remote, zero API)

`nightscout/AndroidAPS` is the canonical AndroidAPS repo (NOT `MilosKozak/AndroidAPS`, which still exists as a redirect/fork). `LoopKit/FreeAPS` MISS — FreeAPS X lives at `ivalkou/FreeAPS`. OmniCore = `winemug/OmniCore` (NOT `ps2/OmniCore`).

## 🚨 NEW PITFALL: `people.tasks` FK blocks orphan-person DELETE (run #3 note is now STALE)

The run #3 note claimed "DELETE people.people of the orphan is FAST (0.23s) because fresh people have no child rows." **This is no longer true.** The enrichment daemon auto-creates a `people.tasks` row (task_type='enrich'/'msv_enrich') for EVERY new person within seconds of insertion. So:

```
ERROR: update or delete on table "people" violates foreign key constraint
"tasks_person_id_fkey" on table "tasks"
DETAIL: Key (id)=(...) is still referenced from table "tasks".
```

**Correct consolidation sequence now:**
1. `UPDATE people.emails SET person_id=<keep> WHERE person_id IN (<dups>);` (re-point emails)
2. `DELETE FROM people.tasks WHERE person_id IN (<all_orphan_ids>);` (clear the auto enrichment tasks)
3. `DELETE FROM people.people WHERE id IN (<dups>);` (now unblocked)

`people.tasks` has **no index on person_id** (only partial indexes on task_type/status), so `DELETE ... WHERE person_id IN (...)` and the FK check on person-DELETE each do a **9.3M-row seq scan**. For ~20 orphans that's ~20 seq scans — batch the task deletes into ONE statement to avoid per-row scans, and give the person-DELETE a generous timeout. `people.tasks` = 9.3M rows as of Aug 19.

## Other pitfalls (this run)

1. **Email-DELETE timeout is lock contention, not size.** `DELETE FROM people.emails` fires the `pipelines_email_id_fkey` RI check (unindexed `email_id`, NOT VALID constraint). pipelines is **10.3M rows** (not 70M — the run #3 figure was stale). A 45s statement_timeout failed once under live enrichment-daemon load; re-running at 280s succeeded immediately. Retry on timeout rather than assuming it's structurally impossible.

2. **Role accounts still slip the name filter.** `"Site owner for open-iaps.app" <open_iaps@hub.org>` passed the org/role-token filter (first="Site", last="owner for open-iaps.app"). Add `'owner'`, `'site'`, `'hub.org'`-style role tokens, or filter `@hub.org` / `@*.org` role emails, to the canonical script.

3. **Corrupt emails with `@..` still slip.** `ghansen@..net.nz` (a `@` + domain concat bug) passed `is_bad_email`. Add a check for `'@..'` or double-dot in the domain (`'..' in domain`).

4. **All-lowercase git names** (e.g. `fedor apanasenko`, `jorge hernandez`) get stored lowercase. Title-case them post-insert: `UPDATE ... SET first_name=initcap(first_name), last_name=initcap(last_name) WHERE first_name=lower(first_name) AND last_name=lower(last_name)`.

## Next-run recommendation

**All 4 remaining big CGM orgs are now swept.** The full contributor-list angle is EXHAUSTED: Nightscout, xDrip, oref0, Loop, openaps (run #3) + Tidepool (blip/platform/uploader), AndroidAPS, iAPS, FreeAPS, OmniCore (run #4) all fully mined. Remaining non-org veins are all saturated/depleted per the SKILL.md query bank. This niche is at ~100% saturation — the cron's `NICHE:FULLY_SATURATED` flag is now legitimately reached. Strong candidate for cron retirement or rotation to a fresh niche.
