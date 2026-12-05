# Training Data Inventory — Aug 7, 2026

Last full scan: 2026-08-07 (Altair cron audit). Re-scan weekly.

## DB Training Examples

- DB: `llm_trainer` / schema: `altair` / table: `gemma4_training`
- Total: 6,175 examples (0 used_in_training)
- Top sources: extract_altair (2,228), extract_meghan-alpha (1,756), session_extract (1,397), extract_lyra (615)
- Top categories: infrastructure (1,727), lead_generation (1,049), lead_intel (848), enrichment (756), troubleshooting (545)
- Top tags: meghan-alpha+infrastructure (659), altair+infrastructure (600), altair+enrichment (552), oliabo_edina+lead_analysis (201)
- Models with examples: altair (2,834), meghan-ceo (1,765), oliabo-city-scout (894), lyra (624)

## On-Disk Training Datasets

| File | Lines | Size | Status |
|------|-------|------|--------|
| `training_datasets/lead_scoring_train.json` | 4,001 | 298K | Ready, not trained |
| `training_datasets/social_extraction_train.json` | 2,001 | 183K | Ready, not trained |
| `training_datasets/hotspot_analysis_train.json` | ~50 | 2.4K | Needs expansion |

## Untapped People DB Sources

- `people.migration_oliabo`: 94,477 records — real lead names, businesses, orgs
- `people.people`: ~204M records (reltuples estimate)
- Scrape JSONs: nashville (36K), atlanta (125K), chicago (3.1K)
- MN statewide scraper (Aug 5): churches, nonprofits, schools

## Live Data Feeds (Agent Dreams → Training)

| Agent | Cadence | Training Value |
|-------|---------|---------------|
| seo-specialist | Nightly | 47 keywords, competition scores, product mapping → Penny-SEO |
| muncheye | Daily | 303 vendors, 2,667 launches, PROMOTE/NEUTRAL/SKIP → Penny-Market |
| blog-specialist | Per shift | 52 content briefs, drafts → Penny-Content |
| lead-enricher | Daily | 1.42M pending, hit-rate patterns → Penny-Triage |
| oliabo-edina | Per cycle | Geographic lead concentrations → Penny-Hotspot |

## Adapter → Data Source Mapping

| Adapter | Best Data Source | Volume | Readiness |
|---------|-----------------|--------|-----------|
| Penny-Scraper | `people.migration_oliabo` | 94K | 🟢 Ready |
| Penny-Social | `social_extraction_train.json` | 2K | 🟢 Ready |
| Penny-Scoring | `lead_scoring_train.json` | 4K | 🟢 Ready |
| Penny-Hotspot | Oliabo Edina events + MN scraper | Expand from 50 | 🟡 Needs work |
| Penny-SEO | seo-specialist dreams | 47 keywords | 🟢 Now trainable |
| Penny-Market | muncheye dreams | 303 vendors | 🟢 Now trainable |
| Penny-Enrich | Enrichment pipeline patterns | Hit-rate data | 🟢 Now trainable |
| Penny-Triage (NEW) | holehe_checkpoint + Vera logs | 1.42M tasks | 🟡 Needs extraction |
| Penny-Content (NEW) | Blog specialist output | 52 briefs | 🟡 Needs formatting |
| Morpheus-EnrichmentRouter (NEW) | Enrichment hit-rate per lead type | TBD | 🟡 Needs extraction |

## Audit Methodology

Repeatable scan for new training opportunities:

1. Query `altair.gemma4_training` for totals, sources, categories, tags
2. Check `training_datasets/` for on-disk JSON files
3. Query `altair.agent_dreams` for recent agent output (7 days)
4. Query `altair.knowledge_bridge` for cross-agent discoveries (3 days)
5. Scan `people_unified.people.*` for untapped data tables
6. Check `~/*scrape*.json`, `~/*lead*.json` for scrape outputs
7. Cross-reference findings against `QLORA_TRAINING_PLAN.md` adapter list
8. Update this file with new sources and adapter mappings
