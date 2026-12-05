# Weekly Penny/Morpheus Capability & Capacity Review

**Cadence:** Every Monday (weekly cron)
**Alternation:** ODD weeks = Capacity Review, EVEN weeks = Capability Expansion Review
**Cron time:** Morning, pre-huddle

## Purpose

The Penny/Morpheus combo is the ecosystem's extraction+analysis engine. This weekly review
ensures the pipeline stays balanced and discovers new capabilities.

## Odd Weeks: CAPACITY REVIEW

Check whether Penny and Morpheus instances are keeping up with demand.

### Steps

1. **Count Penny instances** — check Ollama `ps`, running Python processes using Penny,
   and any batch jobs queued
2. **Count Morpheus instances** — same check for qwen2.5:14b usage
3. **Check pipeline balance** — Penny:Morpheus ratio should be ~1:1 (each produces/consumes
   2-3 chunks per cycle). If Morpheus is falling behind, flag it.
4. **Check throughput** — how many pages/day being scraped vs analyzed
5. **Estimate scaling needs** — based on current backlog and growth rate
6. **Cross-reference QLORA_TRAINING_PLAN.md** — check hardware allocation against observed
   demand
7. **Report recommendations** — scale up, scale down, or maintain

### Key metrics to check

- Ollama loaded models: `ollama list` / `curl localhost:11434/api/ps`
- Python processes: `ps aux | grep -c python3`
- RAM usage: `free -h`
- GPU availability: `nvidia-smi` (may not exist on CPU-only nodes)
- Enrichment pipeline backlog: query `people_unified` task tables

## Even Weeks: CAPABILITY EXPANSION REVIEW

Find new things the Penny/Morpheus combo can do together.

### Steps

1. **Read QLORA_TRAINING_PLAN.md** — understand current adapter landscape
2. **Scan for new production patterns** — look at recently modified Python scripts
   (`find . -name "*.py" -mmin -4320`), new data files, new scraping patterns
3. **Check Ollama models** — are there new fine-tuned models deployed?
4. **Check training data inventory** — what JSON/JSONL files exist, what's unused
5. **Identify new adapter opportunities** — map new patterns → trainable adapters
6. **Update QLORA_TRAINING_PLAN.md** — append new capabilities with priority/impact/training-data
7. **Report to Brian** — what's new, what to train next, what's highest-impact

### Pattern Recognition Guide

When scanning the ecosystem, look for:

- **Automation candidates**: manual scripts doing repetitive work → Penny can learn the pattern
- **Pipeline gatekeeping**: pre-verification scripts → Penny-Triage pattern
- **Tiered processing**: regex→Penny→Morpheus chains → formalize as architecture
- **Data accumulation**: large structured datasets → convert to QLoRA training data
- **Content assembly**: SEO + scraping + content drafts → Penny/Morpheus ContentAssembly
- **Geographic patterns**: city-level business seeding → Penny-LocalBiz auto-generation
- **Entity extraction at scale**: web crawling → structured entities (NEW Aug 30: entity_harvest 284K)
- **Phone-to-SMS pipeline**: phone-verified leads → TCPA-compliant SMS packs (NEW Aug 30: 970K phones > 558K emails)
- **Enrichment routing**: task type → optimal provider (NEW Aug 30: 227K tasks/7d with outcomes)
- **Cross-platform identity**: social handles → person linkage (NEW Aug 30: 26.6K profiles × 67 platforms)
- **Behavioral cloning**: agent traces → autonomous behavior (NEW Aug 30: gemma4_training 6,175 quality-scored)
- **MLM scam detection**: company bios → ponzi/matrix classification (NEW Aug 30: mlm_companies 1,751 labeled)
- **Distributor profiling**: bio + social → recruiter signals (NEW Aug 30: mlm_distributors 732 + social + bios)

### File Locations

| Resource | Path |
|----------|------|
| Training plan | `/home/successbrian/QLORA_TRAINING_PLAN.md` |
| Adapter configs | `/home/successbrian/training_datasets/QLORA_ADAPTERS.md` |
| Training data | `/home/successbrian/training_datasets/*.json` |
| Instagram pipeline | `/home/successbrian/instagram_pipeline/data/*.jsonl` |
| Dallas seed scripts | `/home/successbrian/scripts/seed_dallas_*.py` |
| Penny pre-verify | `/home/successbrian/penny_preverify.py` |
| SearXNG fast consumer | `/home/successbrian/searxng-pipeline/consume_fast.py` |
| Enrichment monolith | `/home/successbrian/scripts/enrichment_monolith.py` |
| Librarian scan reference | `/home/successbrian/.hermes/profiles/altair/skills/devops/librarian/references/penny-morpheus-training-scan-workflow.md` |

### Pitfalls

- **Don't confuse even/odd weeks.** Check `echo $(( ($(date +%d) + 6) / 7 ))` to compute week-of-month.
- **Don't skip the ecosystem scan.** The QLORA plan gets updated by humans too — the live filesystem
  has patterns the plan doesn't know about yet.
- **Cron mode limitations:** `execute_code` and `browser_*` tools are denied in cron mode.
  Use `terminal()` for everything. Scripts that pipe curl to python3 interpreters get blocked
  by security scanning — use `ollama list` instead of `curl localhost:11434/api/tags | python3`.
- **The training plan is the authoritative record.** Always append findings, never replace.

## Aug 30 Capability Expansion Discoveries (Even Week Scan)

### New Data Corridors Identified

1. **Web → Entity → Structured Lead** (Entity Harvest corridor)
   - Source: `ecosystem_central.public.entity_harvest` (284K entities, confidence-scored)
   - Pipeline: Crawler → EntityExtractor → Penny → Lead DB
   - Adapters: Penny-EntityExtractor, Penny-CrawlOptimizer
   - Revenue: Unlocks web→lead pipeline at scale

2. **Phone → SMS Pack → Revenue** (Phone Monetization corridor)
   - Source: 970K phone-verified > 558K email-verified regime change
   - Pipeline: Phones → ContactFusion → SMSPackBuilder → Twilio/outreach
   - Adapters: Penny-SMSPackBuilder, Morpheus-ContactFusion
   - Revenue: $9.7M-24M SMS inventory at $10-25/lead

3. **Enrichment Task → Optimal Provider** (Routing corridor)
   - Source: `people.tasks` 227K/7d with provider outcomes
   - Pipeline: Task input → TaskRouter → Best provider (MSV/Holehe/TT/Vera)
   - Adapter: Penny-TaskRouter
   - Impact: Cuts enrichment waste (73K MSV lookups, many failing)

4. **Social Handle → Platform → Person** (Identity corridor)
   - Source: `people.social_profiles` 26.6K × 67 platforms
   - Pipeline: Handle → PlatformClassifier → SocialLinker → Person
   - Adapters: Penny-PlatformClassifier, Penny-SocialLinker
   - Impact: Cross-platform identity resolution

5. **Agent Trace → Autonomous Behavior** (Reasoning corridor)
   - Source: `llm_trainer.altair.gemma4_training` 6,175 quality-scored traces
   - Pipeline: Traces → AgentReasoning → All Penny adapters
   - Adapter: Penny-AgentReasoning
   - Impact: Teaches Penny HOW to think (tool use, verification, delegation)

6. **Company Bio → Scam Classification** (Protection corridor)
   - Source: `altair.mlm_companies` 1,751 labeled scam_type
   - Pipeline: Company data → MLMScamClassifier → Pipeline filter
   - Adapter: Morpheus-MLMScamClassifier
   - Impact: Protects pipelines from fraud; enables anti-MLM screening product

7. **Distributor Bio + Social → Recruiter Profile** (MLM Funnel corridor)
   - Source: `altair.mlm_distributors` 732 + social_profiles + bios
   - Pipeline: Bio → DistributorProfile → Oliabo MLM funnel
   - Adapter: Penny-DistributorProfile
   - Impact: Identifies recruiter leads for Oliabo funnels

### Updated Training Priority (Data-Readiness-First)

1. **Penny-AgentReasoning** — 6,175 clean, quality-scored agent traces (behavioral cloning base)
2. **Penny-EntityExtractor** — 284K confidence-scored extractions (web→lead unlock)
3. **Penny-SMSPackBuilder** — 970K phone-verified regime change (highest revenue proximity)
4. **Penny-TaskRouter** — 227K/7d tasks with provider outcomes (cuts enrichment waste)
5. **Penny-PlatformClassifier** — 26.6K social profiles × 67 platforms (identity resolution enabler)
6. **Penny-BioExtractor** — 11K bios + 26K social + 284K entity_harvest (massive person corpus)
7. **Morpheus-MLMScamClassifier** — 1,751 labeled scam companies (pipeline protection + product)
8. **Penny-SentimentLabeler** — 11,138 conversations (self-label via AgentReasoning first)
9. **Morpheus-ContactFusion** — 20M phones + 7.6M emails + 284K entity_harvest (hardest loss function)

### Hardware Allocation (Confirmed)

- **Node Echo (RTX 3060, 12GB):** Penny adapters 1-6 sequentially
- **K11 Alpha (RX 780M, 16GB):** Morpheus adapters 7,9