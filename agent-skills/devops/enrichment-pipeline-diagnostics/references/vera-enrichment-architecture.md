# Vera Enrichment Architecture (canonical — corrected + deployed Aug 24, 2026)

Brian corrected the enrichment funnel model during the Aug 24 session. This file records the
canonical architecture + concrete Vera findings so future sessions don't re-mis-model it.

## Canonical funnel (Brian's own words, Aug 24)

1. **MSV is the FIRST step** — primary attempt at every name. `thatsthem` and other similar
   services slot in alongside MSV (roughly equivalent).
2. **MSV finds an email** → route it through **holehe** (validate it's live).
3. **Social media profiles found** → run through **maigret**.
4. **Vera catches everything MSV (and MSV-like) can't find** — the LAST shot. It tries other
   methods to dig up contact info.
5. **Unresolvable names** — open question, no owner yet (as of Aug 24).

Key correction: **Vera is NOT the main enrichment layer.** It is the bottom-of-funnel last
resort. The `verified_msv_enrich` "zombie" is an MSV-stage problem, not a Vera problem.

## WHERE THE CODE LIVES (critical — don't patch the wrong file)

- **LIVE worker:** `/home/people_enricher/scrapers/vera/vera_enricher.py` — managed by systemd
  `vera_enricher.service` (Restart=always). THIS is what runs.
- **STALE copy:** `~/.hermes/profiles/vera/scripts/vera_enricher.py` — an older Jun 23 copy
  that is NOT deployed. Do not edit it.
- **Task creator:** `/home/people_enricher/scrapers/vera/vera_queue_tasks.py` — decides which
  people get a `vera_enrich` task (only after MSV + maigret/social completed, and no existing
  vera task in pending/in_progress/completed).
- Other workers: `vera_agent.py`, `vera_worker.py` in the same dir.

## vera_enricher.py — actual method set (as of Aug 24)

The entire method set is SearXNG + regex grep:
- Claim `task_type='vera_enrich', status='pending'` (batch of 5, FOR UPDATE SKIP LOCKED).
- Per person, run up to 5 queries: `{name} {location}`, `"{name}" email`,
  `{first} {last} email contact`, `{first} {last} {city} phone`, `"{name}" contact information`.
- Regex-grep emails + 10-digit US phones from search snippets AND fetched pages.
- Write found emails to `people.emails` (source='vera_enricher'), mark task completed.

That's the whole "last shot": SearXNG + regex. No LinkedIn lookup, no company-email-pattern
guessing, no public-records fallback.

## Terminal state (person-level) — DEPLOYED Aug 24 evening

Problem: 43,683 persons had MULTIPLE `vera_enrich` tasks (out of 346,332 distinct) — the
"same names over and over" loop.

Root cause: `vera_queue_tasks.py`'s NOT EXISTS guard only checked
`status IN ('pending','in_progress','completed')`. Tasks ending in `blocked` (91,607),
`not_found` (13,992), `failed`, `cancelled`, `done` bypassed the guard → person re-queued.

Fix (deployed):
- Added `people.people.vera_date` (timestamptz) + `people.people.vera_result` (text), mirroring
  the `msv_date/msv_result`, `maigret_*`, `searxng_*` pattern. Partial index
  `idx_people_vera_result WHERE vera_result IS NOT NULL`.
- `vera_result` values: `found` / `no_contacts_found` / `invalid_name` — all terminal.
- Worker stamps `mark_person_vera_result(pid, result)` after each attempt.
- `drain_dead_ended()` completes any pending task for an already-terminal person at cycle start.
- `vera_queue_tasks.py` gained `NOT EXISTS (people.people pp WHERE pp.vera_result IS NOT NULL)`
  on all three queries (count/queue/sample) — terminal persons are never re-queued.

## Standardized notes (attempt_log) — DEPLOYED Aug 24 evening

`enrich_lead()` now returns `{emails, phones, attempt_log, rejected}`. `result_data` carries an
`attempt_log`: per-query `{query, results, emails, phones, pages_fetched}`. This is the raw
material for the future LLM pass ("given what was tried, what else could find this person?").

## Input filter — DEPLOYED Aug 24 evening

`is_valid_person_name()` rejects empty/'?'/numeric/too-short names before SearXNG, stamps
`invalid_name`. Confirmed live: the top queue candidates were `Ms. Matcha`, `Ms. Vie`, and a
blank name — literal non-names being fed to Vera.

## systemd args were silently ignored (fixed Aug 24)

The unit passes `--batch 5 --max-queries 4 --sleep 300 --seed-limit 50`, but the old script's
`if __name__ == '__main__': sys.exit(main_loop())` had NO argparse — all args ignored, so it
churned at the 5s sleep floor every ~80s. Added argparse; now `--sleep 300` actually rests
~220s/cycle. Check: does a deterministic worker's `__main__` actually parse the args its unit
passes?

## KNOWN-UNRESOLVED: phone extraction is noisy (Aug 24)

`extract_contacts()` grabs EVERY 10-digit number on fetched pages. JOEL CIGAN (Hanford CA)
yielded 0 emails but ~50 phones — toll-free (877-271-6421), malformed (557-327218), Bermuda
(441) and DC (202) area codes — none his. The `found` trigger is `if emails: elif phones:`, so
junk-phone-only results get marked `found` (terminal) with no real contact. Phones are NOT
persisted to `people.phones` (only emails are); they just land in `result_data`.

Needs a decision: tighten phone extraction (only numbers near the name / in snippets, not page
footers) OR make `found` email-only and park phones as unverified candidates. This touches the
SMS-lead-pack revenue angle — get Brian's call before changing.

## Entity emails leak through the junk gate (Aug 24)

`pacer@psc.uscourts.gov` was written as a "personal" email. ROLE_LOCAL_PARTS doesn't cover
court/entity inboxes (pacer, clerk-of-court, etc.). Minor, but pollutes `people.emails`.

## Why "Vera" is a tangle, not one pipeline

~10 scripts under the vera dirs all reference `vera_enrich`: spokeo, npi_*, searxng_new,
people_pool, people_crossref, pipeline_crossref, unified_agents, raw_leads, vera_enricher.
`result_data` formats are inconsistent; `vera_enrich` tasks carry statuses (`blocked`,
`not_found`, `done`, `cancelled`) that `vera_enricher.py` never writes. A clean hit-rate is
NOT measurable without normalizing `result_data`.

## Garbage input (confirmed, not hypothetical)

- `msv_lookup` failing ~30K/day flushing a "restaurant" junk import.
- ~40 rows where a `person_id` leaked into `task_type`.
- 1.84M orphan `enrich` queue with no consumer.
- Filter input (reject non-names) BEFORE Vera touches it — now deployed.

## Design direction (Brian, Aug 24) — status

1. ✅ Person-level terminal state — DEPLOYED (vera_result + drain + creator guard).
2. ✅ Standardize notes — DEPLOYED (attempt_log in result_data).
3. ⏳ LLM pass — feed {name + notes} to an LLM to propose new methods; new methods feed a
   method registry `vera_enricher.py` actually reads (the current `vera-enrich-cycle-001` cron
   says "test ONE new method per cycle" but doesn't feed the deterministic worker).
4. ✅ Input filter — DEPLOYED (is_valid_person_name).
5. ⏳ N8N — worth it as the visibility/orchestration layer for steps 3-4, NOT as a replacement
   for the terminal-state fix.
6. ⏳ Phone-noise fix — see KNOWN-UNRESOLVED above.
7. ⏳ 105K stuck historical tasks (91,607 blocked + 13,992 not_found) — one-time reconciliation.
