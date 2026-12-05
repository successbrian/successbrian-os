---
name: entity-identity-resolution
description: Detect and repair lumped entities from name-only matching.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Entity Identity Resolution (people_unified)

## When to use
- A person has 20+ (or 200+) addresses/emails/phones spanning many cities/states.
- You suspect distinct same-named people got merged into one id.
- You're building or fixing how scrapers/imports key people.

## Root cause (the recurring lesson)
Identity was keyed on NAME ALONE. Every "Amy Roy" or "Soo Kim" in the country became one
person_id. Confirmed culprits: the old MSV scraper (relative seeding), `migrate_all.py`
(address migration), and `fec_donor`/funeral/hot-list bulk imports. Result: people.addresses
held 824K distinct (name+city+state) people collapsed into ~39K ids — a 21x lump.

Live audit (Sep 11 2026) confirmed additional ACTIVE duplicate-creating paths beyond the
historical lumping:
- FEC bulk loader copies every CSV row with no dedup (`pipeline/fec-allstates-loader.py`).
- MSV / ThatsThem relative seeding keys on exact full name only and INSERTs a new person
  when no exact string matches (v3 / firefox / verified `_seed_relatives` /
  `_write_related_to`, plus the thatsthem relative insert).
- `people_discovery_swarm.insert_person` and the Thatsthem "split" path use
  `ON CONFLICT DO NOTHING` WITHOUT a conflict target. `people.people` has no natural-key
  unique constraint, so that clause never dedupes — only the surrogate `id` is unique.
- `address_relink.py` creates a parallel `address_reclaim` population alongside originals.
Full file/line map + exact metrics: `references/duplicate-processes-and-metrics-2026-09-11.md`.

**RULE: identity must key on name + city + state (add zip/DOB where available), NEVER name
alone. A bare name is not an identity.**

## Preventing new bad records at ingestion (fragment-table pattern)

Fix upstream, not just after the fact. Two bad-write shapes recur across importers:

- **NULL component** — an importer writes a handle/business name into `first_name` and never
  sets `last_name` (the old `youtube_daemon` stored commenter usernames as `first_name`).
- **Blank component** — a name splitter on a single-token name sets `last = ''`
  (`first = parts[0]; last = ' '.join(parts[1:])`).

Fix is a shared **name gate** plus a **fragments table**, so nothing is silently lost:

1. Gate before every INSERT into `people.people`: require both first and last name non-null,
   non-blank, and passing a junk/stoplist filter. Single-token names, handles, and business
   names fail the gate.
2. Route failures to a `people.raw_fragments` table (source, raw_name, nullable first/last,
   email/phone, city/state, `status='unresolved'`, `reject_reason`, `resolved_person_id`,
   `created_date`) — NOT discarded.
3. Promote later: a resolver moves a fragment into `people.people` only when it gains a valid
   name plus an identity signal (email / normalized phone / address). Handles/businesses
   promote to `people.organizations` instead.

Implementation reference: `references/name-fragments-gate.md` (shared module
`/home/people_enricher/people_fragments.py`, the `people.raw_fragments` DDL, and the exact
writers that were patched).

Note: `ON CONFLICT DO NOTHING` without a conflict target does NOT dedupe when the table has no
unique natural key — the gate (not the conflict clause) is what stops junk. See
`postgres-database-verification`.

## Detecting lumping (read-only forensics)
1. Entity-vs-person gap:
   `count(DISTINCT person_id)` vs
   `count(DISTINCT lower(name)||'|'||lower(city)||'|'||lower(state))` joined from
   people.addresses → people.people. A large gap (entities >> people) = lumping.
2. Bucket distribution of items per person (1, 2-5, 6-20, 21-50, 51-100, 100+). A fat
   tail of 50+ per person = lumping.
3. Multi-state signal: `HAVING count(DISTINCT state) > 1` per person — real people rarely
   have addresses in 2+ states (or 3+ cities).

## Repairing (split/merge re-link)
Reference implementation: `/home/successbrian/scripts/address_relink.py` (built + verified).
Sequence:
1. DRY-RUN (read-only) first: print target entities, split count, merge count, net-new.
2. BACKUP current links before any write: `CREATE TABLE ..._relink_backup AS SELECT id, person_id`.
3. COMMIT in ONE atomic transaction (one psql session — see pitfall; temp tables + BEGIN/COMMIT
   must not be split across `-c` calls):
   - `INSERT` one person per (name+city+state) group, tag `source='address_reclaim'`, store the
     identity key in extra_data via `jsonb_build_object`.
   - `CREATE TEMP TABLE` map (key → new_person_id), index on key.
   - DEDUP child rows within each group first: `DELETE ... USING (SELECT id FROM (SELECT id,
     ROW_NUMBER() OVER (PARTITION BY <identity key + natural child key> ORDER BY id) rn FROM
     child JOIN parent ...) t WHERE rn > 1) d` — REQUIRED when the child table carries a unique
     index on (parent_fk + natural key), else the reassignment aborts (see pitfall).
   - `UPDATE addresses SET person_id = new_person_id` joined on the key.
4. Print the ROLLBACK SQL (restore person_id from backup + `DELETE WHERE source='address_reclaim'`).

## Safe verification of destructive SQL
Run the exact create+reassign SQL against a SMALL SAMPLE (e.g. `LIMIT 3` people) inside
`BEGIN...ROLLBACK`, and assert `created == groups` and `reassigned == addrs`. Nothing commits;
this proves the logic without the full ~785K write.

## Pitfalls
- TEMP tables do NOT survive across separate `psql -c` invocations — run the whole transaction
  in ONE psql session (one `-f` file or one multi-statement `-c`). When the script shells out as
  `sudo -u postgres psql`, a `-f` tempfile FAILS (mkstemp files are 0600, unreadable by postgres);
  pipe SQL via stdin (`subprocess.run(..., input=sql)`) instead.
- UNIQUE-INDEX COLLISION: consolidating duplicate child rows onto one parent violates unique
  indexes on the child table. Real case: people.addresses `idx_addresses_unique` UNIQUE
  (person_id, street, city, state) WHERE street IS NOT NULL AND city IS NOT NULL — 8,520 dup rows
  aborted the reassignment. Fix = the DEDUP step above; match its WHERE to the index's partial
  predicate (NULL street/city rows never collide and can be left alone).
- `memory_writer` reads but cannot own/DDL tables; run writes as `sudo -u postgres`.
- `GROUP BY` over people.people (210M rows) times out under load — run in background with
  notify_on_complete, or restrict via the `state`/`city`/`source` indexes.
- SEPARATE `psql -c` runs are NOT snapshot-consistent on a live 211M-row table. Two aggregate
  counts (e.g. name-only vs name+city+state duplicate groups) can contradict each other
  because each run reads a different MVCC snapshot under constant scraper writes. Compare
  metrics only inside ONE transaction / one psql session, or accept that independent runs are
  point-in-time estimates, not a coherent set.
- "Unusable name" is TWO different populations in people.people: NULL name components
  (~5.3M) vs non-null-but-blank names that `trim()` to '' (~2.4M). Report them separately;
  they have different cleanup strategies (NULL = data gap, blank = data-entry junk).
- The identity-key expression (lower/trim of name, city, state) MUST be identical in the
  INSERT (create) and UPDATE (reassign) steps or addresses won't re-link.
- Name-only "dedup" SQL that collapses same-name rows is the OPPOSITE of correct — it MERGES
  distinct people. Disambiguate by location before dedup.
- The old lumped people keep their (also-lumped) emails/phones/relatives after the address
  re-link; re-linking those is a SEPARATE, harder pass.

## Related
- Property/wealth qualification (next step after correct addresses): see
  `references/property-wealth-enrichment.md`.
- Full address re-link run (AMY ROY case, 8,520 dup rows, exact dedup/reassign SQL, rollback):
  see `references/people-unified-address-relink.md`.
