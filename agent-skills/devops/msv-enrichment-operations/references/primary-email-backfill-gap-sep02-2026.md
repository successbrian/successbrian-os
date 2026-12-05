# Primary-Email Backfill Gap + connection_enrich Attach Step (2026-09-02)

## The single biggest enrichment leak (confirmed cross-agent with Vera)

**Symptom:** 57,578 emails found in 24h (`people.emails`) but only ~3,305 of 53,424 new people (6%) got `primary_email` set. Vera's 8am dream (Sep 2) flagged the same leak independently: "853 contactable out of 53k names (1.6%)".

**The leak is NOT a scraper gap — it is a plumbing gap.** Emails ARE being found (holehe/msv/maigret all write `people.emails`), but they are never wired back to `people.primary_email`. That attach step is a task type that has NEVER run.

## `people.tasks` pending queue (Sep 2 morning)

| task_type | pending | status |
|-----------|---------|--------|
| enrich (generic) | 1,844,179 | abandoned since Aug 2 |
| verified_msv_enrich | 1,572,322 | ~3.1k/day |
| tt_enrich (thatsthem) | 860,253 | ~216/day (~11yr drain) |
| msv_lookup | 606,993 | ~7.5k/day |
| connection_enrich | 451,874 | NEVER run (0 completions ever) |
| holehe_enrich | 426,809 | ~6.7k/day (ramping) |
| msv_enrich | 36,645 | ~4.4k/day (collapsing) |
| maigret_enrich | 17,276 | ~1.6k/day |

**connection_enrich is almost certainly the "attach found email/phone → person.primary_email" step.** 451,874 pending, zero completions ever — it was queued but the worker was never started (or points at a dead service, e.g. gemini-enrichment.service dead since Aug 19).

## Verdict / recommended actions

1. **Confirm `connection_enrich` semantics, then START its worker.** This alone converts ~50k names/day contact-less → contactable. Est $15-30k/month newly-reachable pipeline value once outreach hits them.
2. **Purge/archive dead task types** — 1.84M `enrich` + 860k `tt_enrich` (~30% of the 46GB task table) to unblock claim latency and focus workers on holehe/msv.
3. **Gate `people_discovery_swarm`** — now 49,711/24h = 93% of all new people, 0% email. It compounds the contact-less backlog faster than the attach step (once revived) can drain it.

## Current numbers (Sep 2 morning)

- `people.people`: 209,891,650 total / +53,424/24h
- `primary_email` set: 651,577 (0.31% of all people)
- `people.emails`: 7,892,926 total / +57,578/24h
- `holehe_status`: valid 689,827 (frozen) / invalid 2,029,793 / NULL 5,173,306
- `validation_status`: preverified 4,621,014 / pending 1,975,112 / dead_domain 1,106,754 (+7.5k/24h) / verified 130,019 / invalid 57,969

## Two-column split-brain (still live, partial remediation)

`people.emails` still tracks TWO send-timestamp columns:
- `last_send_at` (no 't') = 858,846 rows — what `record_email_send()` writes
- `last_sent_at` (with 't') = 635,848 rows — what all metrics read

`total_sends>0 AND last_sent_at IS NULL` = 223,027 rows (the "burned cooldown" list; was 419,616 on Sep 1 — partial remediation landed, ~196k reset, 223k remain). The phantom sender cron (`zoom-queue-processor`) is still `enabled=false` — bleed stopped, kill+remediate still open.
