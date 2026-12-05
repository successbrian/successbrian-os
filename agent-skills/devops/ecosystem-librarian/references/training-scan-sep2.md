# Training Scan — Sep 2, 2026

Ecosystem scan for new Penny/Morpheus QLoRA training data. Full text appended to
`/home/successbrian/QLORA_TRAINING_PLAN.md` under "Sep 2, 2026 (Cron Audit)".

## Headline

Four brand-new databases landed (event_intel, waterheater_db, enrichment,
business_intelligence) plus two significant new tables in people_unified
(`resources`, `urls`). Standout new signal: a 6,569-row lead-source catalog and a
25,118-row person→URL attribution graph — the first real "link layer" for the
ContactFusion bottleneck.

## New Training Data Sources

| Source | Volume | Adapter Fit |
|--------|--------|-------------|
| `people.resources` | 6,569 (industry + location + `search_query_used` + `total_leads_found`; 738 distinct messy `resource_type` values) | Penny-SourceRanker, Penny-ResourceTypeNormalizer |
| `people.urls` | 25,118 (person_id → url + `url_type`: searxng 21,888 / website 2,523 / web_search 112 / social 21 / directory 4) | Penny-URLClassifier → feeds ContactFusion |
| `people.insert_queue` | 9,255 inbound person records (name/occupation/phone/email + sources[]/tags[] + priority) | Penny-PersonNormalizer / DedupRouter |
| `people.person_tags` | 777 (tag_type oliabo/edina_prospect + role/occupation notes) | Penny-OrgClassifier seed |
| `event_intel` DB | events 371 + event_sources 361 + tracked_cities 16 + event_chains 3 | Penny-EventChainMapper |
| `waterheater_db` DB | 1,375 leads, fully labeled (urgency/lead_score/category/timeline) | Penny-WHLeadScorer — **SYNTHETIC, do not train** |
| `enrichment` DB | knowledge_base 23 + metro_priority 13 | Penny-Enrich (early, small) |
| `business_intelligence` DB | outreach_recipients/outreach_sends/email_usage | **PERMISSION DENIED (mavity_scout-owned)** |
| `llm_trainer.altair.research_insights` | 184 (question → key_findings[] → actionable → impact) | Penny-ResearchSynthesizer |

## New Adapter Ideas

- **Penny-SourceRanker** (HIGH) — predict which lead-source resources yield leads
  before crawling; turns 171K crawler_logs from history into future crawl targets.
- **Penny-ResourceTypeNormalizer** (MED) — collapse 738 messy `resource_type`
  labels into ~30 canonical types. Prerequisite for SourceRanker/OrgClassifier/CrawlOptimizer.
- **Penny-URLClassifier** (MED-HIGH) — classify URL → type from string + title.
  Unlocks link-layer identity resolution; feeds ContactFusion (biggest revenue bottleneck).
- **Penny-PersonNormalizer / DedupRouter** (MED-HIGH) — normalize + dedup inbound
  records against 209M people at the insert gate.
- **Penny-ResearchSynthesizer** (MED) — question + findings → actionable recommendation.
- **Penny-EventChainMapper** (LOW-MED) — link events across cities by organizer/venue.
- **Penny-WHLeadScorer** — ⚠️ waterheater_db notes say "Generated lead… survey_gen".
  **SYNTHETIC — violates the no-synthetic-leads rule. Do NOT train.** Use only as a
  schema template for real survey data once it lands.

## Key Patterns

1. **Link layer exists now** — `urls` (25K) + `resources` (6.5K) + `verified_profile_map`
   (308K) + `personal_connections` (4.8M) give ContactFusion the supervision that was
   missing. The "20M phones, 1 fusion match" problem has a bridge.
2. **Source catalog = crawl-targeting brain** — `resources` records WHERE leads were
   found (industry + location + search_query_used).
3. **Two new marketplaces stood up** — water_heater dispatch (synthetic) and event_intel
   (small but real organizer-network signal).
4. **Dedup trainable at the gate** — `insert_queue` is where dupes enter the 209M-record DB.
5. **`business_intelligence` outreach corpus locked** — outreach_recipients/sends/email_usage
   owned by mavity_scout. Likely richest engagement ground truth; get access.
6. **Engagement funnel still empty** — `invitation_tracking` has full funnel columns
   (opened/clicked/replied/attended/bounced) but 0 of every event; 2,092 sent, zero opened.

## Pitfalls / Corrections (verified this scan)

- **Cross-database refs not supported** — `SELECT ... FROM ecosystem_central.public.x`
  from a `people_unified` connection fails with "cross-database references are not
  implemented". Query each DB in its own `psql -d <db>` invocation.
- **`money_flow_snapshots` no longer exists** in ecosystem_central. Replaced by the
  `money_flow` family: `money_flow` (136), `money_flow_systems` (12),
  `money_flow_stream_groups` (42), `money_flow_gates` (15), `cashflow_actuals` (2),
  `cashflow_targets` (3). The Aug 29 plan reference to `money_flow_snapshots` (436) is stale.
- **`lead_discovery` is a SCHEMA inside `people_unified`, not a separate DB.**
  `scrape_contents` lives at `people_unified.lead_discovery.scrape_contents`.
- **`invitation_tracking` column is `invite_type`, not `type`.**
- **`business_intelligence` + `contact_management` permission-denied** for `successbrian`
  (owned by postgres / mavity_scout). Flag rather than fail.
- **waterheater_db leads are synthetic** (notes column says "Generated lead … survey_gen").
  Do not treat as a training corpus.

## Growth Since Sep 1

| Table | Sep 1 | Sep 2 |
|-------|-------|-------|
| entity_harvest | 306,993 | 313,403 |
| crawler_logs | 164,828 | 171,320 |
| activities | 62,188 | 66,965 |
| people_organizations | 372,146 | 391,609 |
| agent_learnings | 3,940 | 4,371 |
| people.people | ~209M | 209,894,207 |
| invite_queue | 114,625 | flat |
| invitation_tracking | 2,092 | flat, 0 engagement |

## Standing Bottleneck (unchanged)

Training execution is still stalled — `training_runs` = 46 (unchanged), `training_queue` = 0,
last model `penny:latest` ~Aug 8. Data readiness is solved; scheduling the runs is not.
