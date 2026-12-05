---
name: ecosystem-training-signal-patterns
description: Ecosystem training signal prioritization
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.

## 🎯 Ecosystem Training Signal Patterns — Sep 2026

**Trigger:** When reviewing ecosystem scan data for training opportunities — look for high-value gaps, growth patterns, and underutilized data sources that can be turned into trainable adapters.

**What to look for:**
1. **Deal-score gaps** — AI predicts categories but 0 items have deal_scores (highest value signal)
2. **Growth patterns** — Tables that doubled or grew significantly in 2-3 days (free_model_offers, lead_claims)
3. **Signal quality** — Tables where >99% of entries are one class (intel_inbox: 99.8% potential_leads)
4. **New data sources** — Tables that appeared or grew recently (discovered_domains, extracted_items)
5. **Revenue proximity** — Adapters that directly feed decision engines (DealsDesk grading queue, claim routing)

**New adapter ideas from this session:**
- **Penny-DealScorer**: 21,566 extracted_items with 0 deal_score → train to predict deal quality (highest-value gap)
- **Penny-ContentReadinessClassifier**: 5 ready, 17 draft, 0 published in 37 days → train to detect publishing bottleneck
- **Penny-ExecutionGapDetector**: $0 revenue with 848 graded deals + 5 LPs ready → train to escalate blockers
- **Penny-SourceHealthClassifier**: 11+ dead sources with explicit failure modes → train to save crawl budget
- **QLoRA lead-tagging (MiniCPM5-2B)**: Multi-label campaign tagging on 71K+ vendor_type records
- **Morpheus deal-quality-scoring**: Score deals with grade + confidence (14B model, high-tier)
- **Morpheus lead-quality-scoring**: Rank/grade leads for outreach priority (14B model)

**Source health patterns:**
- **Platform death vs system freeze**: When ALL sources return 0 simultaneously → system-wide freeze (not source-specific). Check systemic cause first.
- **GitHub primary**: When Reddit 403 + Twitter 401 + HN saturated → GitHub commit email extraction yields ~4% per founder
- **Content freeze**: Items in draft >37 days with 0 published = readiness-to-publish decision gap, not generation problem

### 🔴 Critical (IMMEDIATE trainable)
- **Penny-DealScorer**: `extracted_items` has 21,566 items with 0 deal_score. AI knows what items ARE but not whether they're good deals. Directly feeds DealsDesk grading queue. **Train on K11 Alpha RX 780M (16GB).**
- **Penny-ClaimRouter**: `lead_claims` grew 24% in 2 days (29K→36K). Automates lead assignment routing. **Train on Node Echo RTX 3060 (12GB).**
- **Penny-ContentReadinessClassifier** (ELEVATED): 22 content items (5 ready, 17 draft, 0 published in 37 days). Publishing bottleneck detection. **Train on Node Echo RTX 3060 (12GB).**
- **Penny-ExecutionGapDetector** (NEW): Revenue pipeline dead 7+ days (all 8 streams at $0). Learns ready→executed patterns to escalate blockers. **Train on Node Echo RTX 3060 (12GB).**

### 🟠 High priority
- **Penny-FreeModelScout** (Morpheus): `free_model_offers` doubled from 4,705 to 7,679 in 2 days. Active model metadata enables quality/quantization/safety classification. **Train on K11 Alpha RX 780M (16GB).**
- **Penny-IntelLeadClassifier**: `intel_inbox` at 115,204 entries, 99.8% potential_leads. Clean near-perfect classification signal. **Train on K11 Alpha RX 780M (16GB).**

### 🟡 Medium priority
- **Penny-ResourceTypeNormalizer**: `people.resources` has 6,569 entries with 738 messy `resource_type` labels. Can now supplement with `people_organizations.vendor_type` for canonicalization. **Train on Node Echo RTX 3060 (12GB).**
- **Penny-DomainValuator**: `discovered_domains` at 2,657 domains with `dids_score` (avg 7.45). Optimizes crawl budget by predicting domain value before spending compute. **Train on Node Echo RTX 3060 (12GB).**
- **Penny-QueryOptimizer**: `pipeline.query_effectiveness` at 9,027 queries with quality_score 1-10. Reduces wasted SearXNG queries. **Train on Node Echo RTX 3060 (12GB).**

### 🟢 Lower priority
- **Penny-KeywordIntentClassifier**: `keyword_inventory` at 15,145 keywords. MLM/comp plan patterns emerging (MoreMito: 50 keywords, avg opp 6.55). **Train on Node Echo RTX 3060 (12GB).**
- **Penny-SellerClassifier**: `seller_inventory` at 47,429 items + 309 classified sellers. Hardware specialization (cpu_specialist, memory_specialist, nic_specialist). **Train on Node Echo RTX 3060 (12GB).**

**Hardware allocation (updated):**
- Node Echo RTX 3060 (12GB): Penny-DealScorer, Penny-ContentReadinessClassifier, Penny-ClaimRouter, Penny-SourceHealthClassifier, Penny-ExecutionGapDetector
- K11 Alpha RX 780M (16GB): Qwen 2.5 14B adapters (deal-quality-scoring, lead-quality-scoring), Penny-FreeModelScout, Penny-IntelLeadClassifier
- CPU/Ollama (free): MiniCPM5-2B lead-tagging (slower but no GPU cost)

**Key learnings (Sep 2026):**
1. The `deal_score` gap is the single highest-value unresolved training signal — all 21,566 extracted_items have 0 deal_score
2. `free_model_offers` compounds in near-real-time — Morpheus-ModelScout must re-train regularly
3. `lead_claims` at 36K active entries introduces claim routing as a significant trainable task
4. `intel_inbox` steady at 99.8% potential_leads provides a stable classification signal
5. `people_organizations.vendor_type` (71,805 records) can supplement resource_type canonicalization
6. **CONTENT FREEZE PATTERN** — 22 items in content_queue: 5 ready, 17 draft, 0 published in 37 days. Training needed to classify ready vs frozen vs published states
7. **EXECUTION GAP PATTERN** — Revenue ALL $0 MRR for 7+ days across 8 streams. Ready work (deals, content) never converts. Key signal: verify vs sold gap
8. **GITHUB PRIMARY SOURCE PATTERN** — Social platforms dead (Reddit 403, Twitter 401, YouTube dead). HN→GitHub commit extraction yields ~4% per founder. When platforms fail, GitHub is THE source
9. **SOURCE FREEZE PATTERN** — When ALL sources return 0 simultaneously (vs individual source death), check system-wide freeze first. Cycle #1177: 0/545 verified across ALL 10 Got Backup sources

**Anti-patterns to avoid:**
- ❌ Training on `waterheater_db` leads — flagged as synthetic per Brian's standing rule
- ❌ Training on per-campaign enrichment logic — converge on unified Vera enrichment queue instead
- ❌ Ignoring the two-layer cron bug pattern — always audit scheduler health + followup job table before scheduling
- ❌ Training on entity_harvest without first normalizing resource_type labels
- ❌ Training on stale revenue data — always verify current MRR before training revenue-related adapters
- ❌ Assuming content_queue status is publishing-ready — check staleness (37+ days = frozen, not pending)
- ❌ Using all-platforms-dead as evidence of source failure — check source freeze pattern first

**Support files:**
- `references/qlora_training_plan.md` — 3-wave training plan structure, data sources, hardware allocation, blockers, timeline, and key metrics

**Recommended training sequence (Sep 2026):**
1. Penny-DealScorer → closes the highest-value gap, directly feeds DealsDesk
2. Penny-ContentReadinessClassifier → unblocks the publishing bottleneck (5 ready, 0 published)
3. Penny-ClaimRouter → automates lead assignment as claims grow
4. Penny-FreeModelScout (Morpheus) → keeps free-model intel current
5. Penny-IntelLeadClassifier → stable 115K potential_leads triage
6. Penny-ExecutionGapDetector → learns ready→executed gap patterns from $0 revenue data
7. Penny-ResourceTypeNormalizer → enables other adapters by canonicalizing 738 labels
1. Penny-DealScorer → closes the highest-value gap, directly feeds DealsDesk
2. Penny-ContentReadinessClassifier → unblocks the publishing bottleneck (5 ready, 0 published)
3. Penny-ClaimRouter → automates lead assignment as claims grow
4. Penny-FreeModelScout (Morpheus) → keeps free-model intel current
5. Penny-IntelLeadClassifier → stable 115K potential_leads triage
6. Penny-ExecutionGapDetector → learns ready→executed gap patterns from $0 revenue data
7. Penny-ResourceTypeNormalizer → enables other adapters by canonicalizing 738 labels