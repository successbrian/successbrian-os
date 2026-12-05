# Training-Plan Scan — Aug 31, 2026 (metrics + findings)

Appended to `/home/successbrian/QLORA_TRAINING_PLAN.md` as the "Ecosystem Scan — Aug 31" section.
Next scan should diff against these counts to detect growth/drift.

## Headline

`people.prospect_evaluations` matured into a **labeled reasoning corpus**: 21,917 rows, 100%
complete (every row has `social_bio_analysis`, `url_deep_research`, `engagement_pattern`,
`network_quality` JSONB + narrative `overall_report` >50 chars). Evaluator=`ai_system`;
pipelines = oliabo_zoom 9,744 / oliabo_fresno 9,489 / oliabo_drjerryzoom 2,684. Paired with
`people.prospect_scores` (20,789): `temperature` cold 18,978 / warm 1,311 / hot 500 +
`priority_rank` + `rationale`. Cleanest supervised signal→report task in the ecosystem.

## New / changed training-source counts (diff vs Aug 30 plan)

| Source | Aug 31 count | Prior | Note |
|--------|-------------|-------|------|
| `people.prospect_evaluations` | 21,917 | (new) | 100% complete reasoning corpus |
| `people.prospect_scores` | 20,789 | 10,228 (Aug 13) | now labeled temperature + rationale |
| `people.pending_evaluations` | 186,814 | 152K (Aug 19) | eval queue |
| `people.personal_connections` | **4,579,231** | 9.6M (Aug 19 note) | ⚠️ DISCREPANCY — Aug 19 claimed 9.6M edges; live count 4.58M. Verify which is right (prune? different column?) |
| `people.addresses` | 1,119,595 | (new) | street/city/state/zip/country/address_type |
| `people.search_discoveries` | 318,834 | 315K (Aug 19) | ~flat |
| `people.verified_profile_map` | 308,030 | 308K (Aug 19) | flat |
| `people.qwen_task_log` | 194,301 | (new) | model_name/processing_time/status |
| `people.email_engagement_dashboard` | 7,688,245 | (new) | cadence tracker, NOT engagement (see pitfall) |
| `people.tasks` | 9,118,675 (473,760 last 7d) | 226K/7d (Aug 30) | throughput DOUBLED |
| `public.fec_2022_staging` | 313,042 | (new) | FEC donors: name/city/state/occupation/total_donated |
| `public.searxng_raw` | 458,961 | (new) | query + raw_json + qwen_pass label |
| `public.scrape_logs` | 184,356 | (new) | node/level/event/payload |
| `ecosystem_central.extracted_items` | 21,566 | (new) | |
| `ecosystem_central.people_organizations` | 372,146 | (new) | separate from people_unified.organizations (26,610) |
| `ecosystem_central.agent_learnings` | 3,509 | (new) | |
| `ecosystem_central.intel_inbox` | 115,204 | (new) | |
| `llm_trainer.altair.heartbeat_log` | 116,754 | (new) | + shift_briefing_logs 16,647 |
| `people.org_tasks` | 98,372 | 55,842 (Aug 30) | growing |
| `entity_harvest` | 303,610 | 284,082 (Aug 30) | growing |
| `crawler_logs` | 158,075 | 151,361 | growing |
| `activities` | 57,190 | 52,209 | growing |
| `mlm_companies` | 937 | 1,751 (plan claim) | ⚠️ CORRECTION — actual is 937, location `altair.altair` |
| `mlm_distributors` | 732 | 732 | unchanged |

## New adapter ideas (Aug 31)

- **Penny-EvalReasoning (NEW HIGH)** — `prospect_evaluations` 21.9K signal→report pairs. Teaches synthesis.
- **Penny-RelationshipMapper (NEW MED-HIGH)** — personal_connections 4.58M + verified_profile_map 308K + id_map 280K.
- **Penny-AddressParser (NEW MEDIUM)** — addresses 1.1M.
- **Penny-DonorExtractor / Morpheus-WealthSignal (NEW MEDIUM)** — FEC 313K donors.
- **Penny-CadenceClassifier (NEW MEDIUM)** — email_engagement_dashboard cadence_state labels.
- **Penny-SearchQualityRouter (NEW MEDIUM)** — searxng_raw 458K qwen_pass.

## Upgraded existing adapters

- **Penny-Scoring** — was "to be defined", now LABELED (prospect_scores temperature + rationale).
- **Penny-AgentReasoning** — now 6.2K gemma4 + 194K qwen_task_log + 3.5K agent_learnings + 116K heartbeat_log.
- **Morpheus-ContactFusion** — now has supervision (personal_connections connected_person_id + verified_profile_map + id_map + search_discoveries).
- **Penny-MultiChannelReachDecider** — BLOCKED: recommended_channel is degenerate (all "email").

## Revised priority (Aug 31)

1. Penny-EvalReasoning · 2. Penny-AgentReasoning · 3. Penny-EntityExtractor ·
4. Penny-RelationshipMapper · 5. Penny-Scoring · 6. Penny-SMSPackBuilder ·
7. Penny-TaskRouter · 8. Penny-CadenceClassifier · 9. Penny-DonorExtractor ·
10. Penny-AddressParser · 11. Morpheus-ContactFusion (last, hardest loss).
