---
name: people-identity-resolution
description: Resolve people identity; key on name+city+state, not name.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# People Identity Resolution

## Trigger
Use when creating, matching, deduping, or re-linking people records in
`people_unified.people` — especially addresses/phones/emails/relatives attached to a
person — or when auditing why records look "merged" / "lumped" / over-attached.

## Core Rule
**Never key a person record on name alone.** Always disambiguate with
`name + city + state` (add zip when available). Name-only matching is the root cause
of the worst data corruption in this ecosystem.

## The Failure Mode ("lumping")
When a scraper/importer matches on name only, every same-named person collapses into
ONE `person_id`. Real case: "AMY ROY" (FEC donor) became one id with 249 addresses
across 40 states / 224 cities — actually ~249 distinct donors. At scale this produced
1.12M address rows collapsed onto 38,827 people, when they actually represent ~824K
distinct `(name, city, state)` people (~21x lump).

Confirmed culprits:
- Old MSV scraper versions: relative seeding set `source='msv-relative:<parent>'` and
  matched relatives by name only (current scraper uses `source='msv_scraper'`).
- The migration script `migrate_all.py` (`/home/agents/workspace/`): matched old→new
  people by name only (`normalize_name` → `matched_person_id`) and exploded name-keyed
  `msv_addresses` JSON arrays into `people.addresses`.

## Diagnosis (read-only)
Full SQL in `references/lumping-diagnosis-and-relink.md`. Summary:
- addresses-per-person distribution (buckets 1 / 2-5 / ... / 100+) — a fat tail = lumping.
- distinct `(name+city+state)` vs distinct `person_id` count — a big gap = lumping.
- source breakdown of address rows per person source to find the culprit importer.

## Remediation (re-link)
One person per `(name, city, state)` group; reassign each address to its correct
person. Always dry-run → commit with a backup table for rollback. Full recipe in the
reference file.

## Pitfalls
- **Unique constraint collision:** `people.addresses` has `idx_addresses_unique`
  `(person_id, street, city, state)` WHERE street/city NOT NULL. Reassigning two
  duplicate addresses to one person violates it. Add a dedup step BEFORE reassign:
  `ROW_NUMBER() OVER (PARTITION BY lower(name), city, state, street ORDER BY id)` and
  delete `rn > 1`.
- **Residual ambiguity:** `name+city+state` still merges same-name-same-city people
  (e.g. Miami "Ileana Suarez" ×44 addresses across 22 zips). Only deep data
  (FEC employer/occupation, or zip-level) splits those.
- **Permissions:** `memory_writer` has DML (INSERT/UPDATE/SELECT/DELETE) but NOT DDL.
  `CREATE TABLE`/`CREATE INDEX` on `people.*` requires `sudo -u postgres`, then
  `GRANT SELECT,INSERT,UPDATE,DELETE ON <table> TO memory_writer` (plus `GRANT
  USAGE,SELECT ON SEQUENCE <table>_id_seq`).
- **psql scripting:** use `--csv -t`, NOT `--csv -t -A` (the `-A` silently switches to
  pipe-separated output). Parse multi-column results with `csv.reader(io.StringIO(...))`;
  extract JSONB fields individually (`prompt_data->>'field'`) rather than
  `json.loads` on CSV text.

## Reference
`references/lumping-diagnosis-and-relink.md` — exact diagnostic SQL + the re-link recipe.
