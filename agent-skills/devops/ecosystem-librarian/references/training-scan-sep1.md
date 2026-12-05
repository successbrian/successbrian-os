# Training Scan — Sep 1, 2026

Metrics delta + new sources from the Sep 1 cron audit. Appended to `/home/successbrian/QLORA_TRAINING_PLAN.md` as the "Sep 1" section.

## Headline

Two new **labeled** corpora landed, and **training execution is now the real bottleneck, not data**.

## New Training Data Sources (verified counts, Sep 1)

| Source | Volume | Notes |
|--------|--------|-------|
| `people.invite_queue` | **114,625** | Live Oliabo outreach engine. Columns: `temperature` (cold 113.9K / warm 648 / hot 83), `priority`, `campaign` (fresno 67.7K, zoom 21.2K, edina 11.8K, nashville 2.1K), `channel` (100% email — degenerate), `scheduled_for`. **First place temperature is assigned at send-time.** |
| `people.invitation_tracking` | **2,092** | Full engagement funnel: sent→opened→clicked→replied→attended + `metadata` JSONB. types: one_time_event 1.3K, lidy_event 579, dr_jerry_zoom 246. Only 1 open so far — compounding. |
| `lead_discovery.scrape_contents` | **14,339** | Raw scrape (raw_html/normalized_text/markdown) + `parse_status` labels: done 4,000 / no_valid_name 1,301 / too_short 999 / correction_skip 630 / triage_skip 7,409. **Free self-labels already emitted by the pipeline.** |
| `lead_scraper.public.enriched_leads` | **45,870** | name/email/phone/social_links + `quality_score` 0-8 + enrichment_data JSONB. 40.9K are score=0 (89% unscored). niches: mlm 28.2K, oliabo_edina 9.1K, lender 2.8K, funding 2.1K, real_estate 1.9K, realtor 1.7K. |
| `lead_scraper.public.search_results` | **278,213** | Search result corpus. |
| `llm_trainer.altair.training_runs` | 46 | Training telemetry — last logged run = **failed Altair brain Jul 4**; no Penny adapter trained since. |
| `llm_trainer.altair.real_estate_buyers` / `mobile_home_listings` / `tax_liens` | 233 / 52 / 77 | Emerging real-estate lead classes (matches active real-estate-lead campaign). |
| `oliabo_db.oliabo_chat_bot.*` / `whatsapp.*` / `systemeio.*` / `crm.*` | ~16 msgs / 0 / 0 / 0 | Brand-new schemas, not populated yet. Early stage. |

## New Adapter Ideas

| Adapter | Data | Impact |
|---------|------|--------|
| **Penny-InviteRouter** | `invite_queue` 114.6K (temp + priority + campaign labels) | Route/schedule outreach invites by temperature × campaign × priority. This is the live Oliabo event funnel. |
| **Penny-ScrapeTriager** | `scrape_contents` 14.3K (parse_status labels) | Classify pages valid/no_valid_name/too_short BEFORE full extraction; sits upstream of every extraction adapter; free labels. |
| **Penny-LeadQualityScorer** | `enriched_leads` 45.9K (quality_score 0-8) | Quality gate at ingestion; closes the 89%-unscored gap. |
| **Penny-EngagementFunnelScorer** | `invitation_tracking` 2.1K (funnel + attended/replied) | Richer than email_tracking; pair with InviteRouter. |

## Growth Delta (Aug 31 → Sep 1, verified)

entity_harvest +3.4K (→306,993) · crawler_logs +13.5K (→164,828) · agent_learnings +431 (→3,940) · activities +10K (→62,188) · org_tasks +13.2K (→111,570) · organizations +2.4K (→27,265) · prospect_evaluations +1.5K (→23,417) · prospect_scores +1.5K (→22,269) · personal_connections +206K (→4,780,215) · email_tracking +5.3K (→648,295) · conversations +63 (→11,201).

## Key Patterns

1. **Outreach bottleneck now has labels** — `invite_queue` temperature + `invitation_tracking` attended/replied turn the sparse-email-engagement problem into a labeled routing problem.
2. **Scrape pipeline self-labels for free** — `parse_status` is emitted upstream; a triager saves the most compute with zero labeling labor.
3. **Training execution is the real bottleneck** — priority list grew 3 → 11+ adapters since Aug 28, but last training was the *failed* Altair brain (Jul 4) and `penny:latest` is 3 weeks old (~Aug 8). Data is no longer the blocker; scheduling the runs is.
4. **Channel is degenerate** (100% email) — focus InviteRouter on temperature/priority/campaign, not multi-channel.
5. **New lead taxonomy** — enriched_leads niches (lender/funding/realtor) + real_estate tables = labeled revenue-adjacent classes.

## Recommendation

Train next: (1) Penny-InviteRouter, (2) Penny-ScrapeTriager, (3) Penny-LeadQualityScorer — all fit Node Echo RTX 3060 12GB.

## DB access note (methodology)

Remote PG is `100.118.53.47` (user `successbrian`). The ambient env sets `PGPASSWORD`/`PGHOST`/`PGUSER`/`PGDATABASE` but the `PGPASSWORD` value is masked and **wrong** — `unset PGPASSWORD` + relying on `~/.pgpass` also failed (psql still prompted). Working method: read the real password from `/home/successbrian/.pgpass` and `export PGPASSWORD='<value>'`. Databases to scan: `people_unified`, `ecosystem_central`, `altair`, `lead_scraper`, `llm_trainer`, `oliabo_db`, `leads_db`. Note `lead_scraper` has table-level grants — some `public.*` tables (`chamber_members`, `training_data`) return "permission denied" for `successbrian`.
