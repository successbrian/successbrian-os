# Penny/Morpheus Training Plan — Recurring Ecosystem Scan Workflow

The QLoRA training plan lives at `/home/successbrian/QLORA_TRAINING_PLAN.md`. A recurring cron
("review the ecosystem for improved training ideas for Penny and Morpheus") appends a dated
"Ecosystem Scan — <date> (Cron Audit)" section each run. This reference is the procedure + DB map
so a future run doesn't rediscover it by trial.

## Procedure (order matters)

1. **Read the plan first** — `read_file /home/successbrian/QLORA_TRAINING_PLAN.md` (~800 lines, paginate).
   The last section tells you the prior recommendation and the "delta" baseline you measure against.
2. **Read the latest `lead-enricher` dream** — the single richest signal. In the `altair` DB:
   `SELECT content FROM agent_dreams WHERE agent='lead-enricher' ORDER BY created_at DESC LIMIT 1;`
3. **Scan all dreams (24h)** — `SELECT agent, left(content,200), created_at FROM agent_dreams WHERE created_at > NOW() - INTERVAL '24 hours' ...`
4. **Scan knowledge_bridge (24h)** — column is `source` (NOT `sender`), plus `target`, `message`, `created_at`.
5. **Check training-relevant table counts** (see DB map): `gemma4_training`, `mlm_companies`,
   `mlm_distributors`, `content_ideas`, `opportunity_mine`.
6. **Find new files/scripts** — `find /home/successbrian -maxdepth 2 -type f -mmin -2160 -not -path '*/node_modules/*' -not -path '*/.git/*' -not -path '*/vendor/*' -not -path '*/.hermes/*'`.
   New seed scripts / SQL schema files / landing-page builders = new data sources.
7. **Append a dated section** with this consistent shape:
   - `### 🚨 <headline regime change>` (the biggest new signal)
   - `### New Training Data Sources (since <date>)` — table: Source | Volume | Adapter Fit
   - `### 🆕 NEW Adapter Ideas (<date>)` — Problem / Solution / Training data / Impact
   - `### Existing Adapter Status Updates` — Adapter | Prior | New (mark RE-SCOPED / UPGRADED / KILL)
   - `### Key Pattern` — the cross-cutting insight
   - `### Recommendation (<date>)` — ordered, data-readiness-first

## DB map (discovered by trial — do NOT re-derive)

| Database | Schema.table | What it holds |
|----------|--------------|---------------|
| `altair` | `public.agent_dreams` | agent dreams — `agent` + `content` + `created_at` |
| `altair` | `public.knowledge_bridge` | **columns `source`, `target`, `message`** — NOT `sender` |
| `altair` | `public.gemma4_training` | exists but NOT the real corpus (empty/wrong table) |
| `altair` | `altair.mlm_companies` | 937 MLM/ponzi companies (behindmlm.com scraper; `scam_type`, `founders`, `source_urls` jsonb) |
| `altair` | `altair.mlm_distributors` | 732 distributors (`company`, `rank_title`, `estimated_earnings`, `social_links`) |
| `altair` | `altair.content_ideas` | ~15 structured SEO/content rows (`target_keyword`, `search_volume`, `competition`, `trend_direction`, `monetization_angle`, `niche`) |
| `altair` | `public.opportunity_mine` | small/volatile (395 → 2 across scans — don't over-index) |
| `llm_trainer` | `altair.gemma4_training` | **THE 6,175-row corpus** (agent-behavior extractions: `messages` jsonb + `quality_score` 1-5 + `tags`) |
| `people_unified` | `people.people` | 206M rows; phones (970K distinct) now outnumber emails (558K) |
| `ecosystem_central` | `public.entity_harvest` | **284,082** extracted entities (phones, companies, emails, websites, telegram, whatsapp) with confidence scores |
| `ecosystem_central` | `public.crawler_logs` | 151,361 execution traces (city, category, items_found, pages_scanned, messages) |
| `ecosystem_central` | `public.activities` | 52,209 node-service heartbeats + system operations |
| `people_unified` | `people.tasks` | 226,799 tasks/7d (MSV, Holehe, TT, Vera, MSV-enrich) — enrichment routing labels |
| `people_unified` | `people.conversations` | 11,138 rows, 0 with sentiment (ALL NULL) — needs self-labeling |
| `people_unified` | `people.social_profiles` | 26,599 across 67 platforms — cross-platform identity resolution |
| `people_unified` | `people.email_tracking` | 642,983 events (624K sent, 539 bounced, 89 opens, 3 clicks) — engagement ground truth |

Connection: `psql -h /var/run/postgresql -U successbrian -d <db>` (socket, no password).

## Pitfalls

- **`knowledge_bridge` has no `sender` column** — querying `sender` errors out. Use `source`.
- **`gemma4_training` exists in TWO places.** Real 6,175-row corpus = `llm_trainer.altair.gemma4_training`,
  NOT `altair.public.gemma4_training`. This wrong-table mistake caused a false "0 rows" correction on Aug 10.
- **`content_ideas` is small now (~15 rows).** An earlier scan reported "119 keywords" — a different
  table/metric, not `altair.content_ideas`. Verify the table you're quoting, not the last scan's number.
- **`opportunity_mine` row count is volatile** (395 → 2). Not a stable corpus.
- **The bottleneck moves downstream every scan** — Aug 10 enrichment spiral → Aug 13 email outreach →
  Aug 14 SMS sequencing. When "X is resolved", the new blocker is one step downstream. Scan for the
  NEXT gate, not the one that just cleared.

## Aug 14 scan snapshot (what "new" looks like)

- **Regime change:** phones (970,202) > emails (558,379) for the first time; vera email engine drained (0 pending).
  Money angle: 970K phone-verified × $10-25 = $9.7M-24M SMS inventory unmonetized.
- **New adapters:** Penny-SMSPackBuilder (HIGH), Morpheus-MLMScamClassifier (MED-HIGH),
  Penny-PitchGenerator (MEDIUM, corpus = GotBackup's 2,454 hand-written "why" narratives), Penny-CaptchaDetector (LOW-MED).
- **Re-scopes:** Penny-PhoneEnrich → fold into Penny-SMSPackBuilder; Penny-MLMFunnel upgraded with company+distributor corpus.
- **Recommendation:** train Penny-AgentReasoning first (6,175 clean examples, no data engineering); promote
  Penny-SMSPackBuilder over Penny-EmailRouter; re-activate the idle SearXNG self-improvement loop (`self_improvement.py`).

## Aug 30 scan snapshot (what "new" looks like)

- **Regime change #1 — Entity Harvest at Scale:** `ecosystem_central.public.entity_harvest` = **284,082** extracted entities (191K phones, 88K companies, 4K emails, 13 websites, 7 telegram, 4 whatsapp) from live web crawling with confidence scores. Crawler_logs (151K) + activities (52K) provide execution traces.
- **Regime change #2 — Phone > Email Monetization:** 970K phone-verified > 558K email-verified = **$9.7M-24M SMS inventory** unmonetized. TCPA-compliant SMS pack generation now highest revenue proximity.
- **New training corpus confirmed:** `llm_trainer.altair.gemma4_training` = **6,175 rows** agent-behavior extractions (messages JSONB + quality_score 1-5 + tags) — cleanest behavioral cloning data in ecosystem.
- **MLM intel corpus:** `altair.mlm_companies` = 1,751 (scam_type labeled); `altair.mlm_distributors` = 732 (earnings, social_links).
- **Social profiles explosion:** `people.social_profiles` = 26,599 across **67 platforms** (Twitter 3.4K, GitHub 2.7K, Snapchat 1.8K, Discord 1.8K, eventbrite 1.8K, Patreon 1.8K, YouTube 1.6K, etc.) — platform classification now viable as separate adapter.
- **Enrichment task corpus:** `people.tasks` (7d) = 226,799 tasks (73K MSV, 50K Holehe, 34K TT, 31K Vera, 28K MSV-enrich) — enables Penny-TaskRouter.
- **Content ideas growth:** `altair.content_ideas` = 498 rows (target_keyword, volume, competition, monetization_angle).
- **New adapters:** Penny-AgentReasoning (HIGH), Penny-EntityExtractor (HIGH), Penny-SMSPackBuilder (HIGHEST), Penny-TaskRouter (HIGH), Penny-PlatformClassifier (HIGH), Penny-CrawlOptimizer (MEDIUM), Morpheus-MLMScamClassifier (MED-HIGH), Penny-DistributorProfile (MEDIUM).
- **Re-scopes:** Penny-BioExtractor UPGRADED (entity_harvest adds 284K positive examples); Penny-SocialLinker UPGRADED (67 platforms → separate PlatformClassifier); Penny-SentimentLabeler UPGRADED TO HIGH (11,138 conversations ALL NULL; self-label via Penny-AgentReasoning first).
- **Recommendation:** train Penny-AgentReasoning first (teaches HOW to think); then Penny-EntityExtractor (web→lead unlock); then Penny-SMSPackBuilder (revenue proximity); then Penny-TaskRouter (cuts enrichment waste); then Penny-PlatformClassifier (enables identity resolution). Penny adapters on Node Echo RTX 3060; Morpheus adapters on K11 Alpha RX 780M.