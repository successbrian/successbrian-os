---
name: people-unified-identity-integrity
description: Detect entity lumping (merged people) in people_unified.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# People Unified — Identity Integrity Forensics

## When to use
- Suspect distinct people got merged into one record ("did we lump everyone together?").
- Auditing address/phone/email coverage or relationship-attribution accuracy.
- A distinct-person count looks implausibly low (e.g. ~1.1M addresses on only ~38K people).

## Core truth (root cause)
The people_unified pipeline historically keyed identity on NAME ONLY —
`LOWER(first_name||' '||last_name) = LOWER(name) LIMIT 1`. Distinct same-named people
collapse onto one `person_id`. The fix EVERYWHERE is to disambiguate on
**name + city + state** (zip where available), never name alone.

## Detection queries (run as `memory_writer`; `people.people` ≈ 210M rows — prefer index-backed cols)
1. Addresses-per-person bucket distribution — heavy 50+/100+ tails = lumping:
   `SELECT CASE WHEN cnt=1 THEN '1' WHEN cnt<=5 THEN '2-5' WHEN cnt<=20 THEN '6-20' WHEN cnt<=50 THEN '21-50' WHEN cnt<=100 THEN '51-100' ELSE '100+' END bucket, count(*), sum(cnt) FROM (SELECT person_id, count(*) cnt FROM people.addresses GROUP BY person_id) x GROUP BY 1 ORDER BY min(cnt);`
2. Multi-location per person (strongest signal — movers don't live in 40 states):
   `SELECT count(*) FROM (SELECT person_id FROM people.addresses GROUP BY person_id HAVING count(DISTINCT state)>1) x;`
   If most address-bearing people span 3+ cities / 2+ states, they are merged entities.
3. True-person vs collapsed (the lump ratio):
   `SELECT count(DISTINCT lower(trim(name))||'|'||lower(trim(city))||'|'||lower(trim(state))) AS true_people, count(DISTINCT person_id) AS collapsed FROM people.addresses a JOIN people.people p ON p.id=a.person_id;`
4. Source breakdown to find the culprit writer:
   `SELECT p.source, count(*) addr_rows, count(DISTINCT a.person_id) people FROM people.addresses a JOIN people.people p ON p.id=a.person_id GROUP BY p.source ORDER BY addr_rows DESC;`

## Root-cause tracing
- Current scraper code often does NOT write the field in question. Verify with a broad grep that INCLUDES backups:
  `grep -rn "INSERT INTO people.addresses" /home/people_enricher` (`.bak/.v2/.truncated` are text files — a `*.py`-only glob misses them).
- The culprit is usually OLD scraper versions + one-off migration scripts
  (`/home/agents/workspace/migrate_all.py`, `/home/python_unsorted/*.py`) that matched name-only.
- The current MSV scraper parks addresses/relatives in `extra_data` JSON (`msv_addresses`,
  `msv_relatives`) and does NOT write `people.addresses` or `people.personal_connections`.

## Pitfalls
- `msv_date` (or any "last enricher touched" timestamp) counts DISCOVERY, not enrichment. Never use it as a quality/throughput metric — count canonical writes (emails/phones/addresses rows) instead.
- `personal_connections` rows with `connected_person_id IS NULL` are UNLINKED — presence ≠ correct attribution. Check link quality (unlinked / name_mismatch / null_connected_name) separately.
- `people.tasks.person_id` is NOT NULL. To create per-donor re-fetch tasks against lumped people, put the disambiguated identity (name+city+state+zip) in `prompt_data`/`notes` and reference the lumped `person_id`.

## Fix direction
- One-time re-link: split collapsed `person_id`s into correct people keyed on name+city+state.
- Going forward: one shared "resolve-or-create person" resolver keyed on name+city+state, used by every scraper AND every migration/import script — never name alone.

See `references/lumping-forensics.md` for the exact queries, the 2026-09 session findings, and the FEC/property follow-ups.
