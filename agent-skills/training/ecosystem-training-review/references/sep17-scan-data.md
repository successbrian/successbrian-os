# Sep 17 Scan Data — Ecosystem Training Review

Session-specific data from the Sep 17, 2026 ecosystem scan.

## Table Counts (Sep 17)

| Table | Count | Delta since Sep 16 | Growth Rate |
|-------|-------|---------------------|-------------|
| `public.second_brain` | 24 entries (incl. new QLoRA scan) | +23 entries | Daily scan updates |
| `public.agent_dreams` | 12+ entries (Oliabo-lead, Vera, DealsDesk, Real Estate, Blog, Social Media, Monetization) | +11 entries | Overnight agent dream burst |
| `public.knowledge_bridge` | 15+ entries (altair/all targets) | +14 entries | Cross-agent message flood |
| `people.social_profiles` | 52,005 | unchanged | Platform variant normalization completes |
| `people.raw_fragments` | 2,558 | unchanged | Name validation gate stable |
| `people.emails` | 8,008,534 | +0 | New emails = acquisitions, verification still at 143 total |
| `people.tasks` (msv_enrich) | 2,283,109 pending, 0 in_progress | unchanged | STALLED pipeline |
| `lead_claims` | 36,175 | +3,610 (24% growth) | Ownership tracking expanding |
| `free_model_offers` | 7,679 | unchanged | Model intelligence stable |
| `extracted_items` | 21,566 | unchanged | Hardware item extraction gap persists |
| `discovered_domains` | 2,693 | +36 | Domain catalog maturing |
| `general_scout_leads` | 1,089,151+ | +329 today | Service-trade pipeline active |
| `people.people` | 211,024,190 | +2,000,000 | Entity extraction at scale |

## Platform Normalization (social_profiles, Sep 17)

| Label | Count | Normalized |
|-------|-------|------------|
| youtube / YouTube | 9,467 | youtube |
| twitter.com / twitter / Twitter | 7,389 | twitter |
| office365.com | 6,403 | office365 |
| spotify.com | 5,091 | spotify |
| github / GitHub | 2,763 | github |
| "Using sites database" | 2,352 | unknown |

**Total variants: 15+** (stable, not expanding further)

## New Training Signals (Sep 17)

### 1. SourceHealthClassifier Training Data

**FROM:** `public.knowledge_bridge` + `public.agent_dreams` (Sep 17)

**CONTENT:** 11 explicitly dead sources + 4 viable sources

**SAMPLE EXTRACT:**
```
11 dead: Reddit 403, Twitter 401, HN Algolia saturated, YouTube 429, Quora empty, Vera Gemini 403, Holehe/Thatsthem bot-detected, MSV queue denied, iTunes RSS saturated, WordPress broken, Mastodon 403
4 viable: HN Show HN + GitHub commit, HN about-field (karma>5), GitHub commit (Crypto), Blog/about page (Git clone)
```

**TRAINING TARGET:** Binary classifier (source_is_worth_crawling)

**IMPACT:** Stop Penny from wasting compute on dead sources. Direct crawl budget savings.

### 2. EnrichmentYieldPredictor Training Data

**FROM:** Same knowledge_bridge + agent_dreams source

**CONTENT:** Per-method yield rates with explicit success/failure

**SAMPLE EXTRACT:**
```
7.3% yield: HN Show HN + GitHub commit email extraction (8/151)
2.6% yield: HN about-field extraction (5/192) karma>5 threshold
100% fill/0% contact: Ollama occupation enrichment (Edina MN cohort)
0% yield: Vera Gemini, Holehe/Thatsthem, MSV queue, Reddit, Twitter, YouTube, Quora, Mastodon
```

**TRAINING TARGET:** Multi-class classifier predicting contact vs metadata enrichment

**IMPACT:** Teaches Penny to choose which enrichment method to call based on expected outcome.

### 3. ContactRoutingValidator Training Data

**FROM:** people_unified junction tables + sampled name-mismatch emails (913)

**CONTENT:** Schema routing failures, people records exist but emails/phones/addresses empty

**SAMPLE EXTRACT:**
```
913 emails created in last 4h with NULL holehe_status
100% of sampled emails show name-email mismatch
```

**TRAINING TARGET:** Binary classifier detecting junction table routing failures

**IMPACT:** Prevents Penny from trusting contact data that doesn’t exist in junction tables.

### 4. EnrichmentQueueHealthClassifier Training Data

**FROM:** people_unified.tasks (msv_enrich)

**CONTENT:** Exact queue metrics showing STALLED state

**SAMPLE EXTRACT:**
```
people_unified.tasks: msv_enrich pending 2,283,109, in_progress 0, completed_today 6,775
people_unified.tasks: pending_evaluations 328,732
```

**TRAINING TARGET:** Classifier distinguishing STALLED vs SLOW vs OK pipeline states

**IMPACT:** Early detection of enrichment collapse before revenue impact.

### 5. ContentReadinessClassifier Training Data

**FROM:** public.content_queue / public.content_items

**CONTENT:** 110 ready pieces, 12 drafts, 0 published in 37 days

**SAMPLE EXTRACT:**
```
110 content items in public.content_queue with status='ready'
12 items in public.content_queue with status='draft'
0 items in public.content_items with status='published' since Sep 11
```

**TRAINING TARGET:** Binary classifier (ready-to-publish vs draft/frozen)

**IMPACT:** Unblocks biggest ecosystem bottleneck — 110 ready content pieces sitting unpublished.

### 6. SystemHealthClassifier Training Data

**FROM:** public.monitoring_system_health

**CONTENT:** Cascading infrastructure failure patterns

**SAMPLE EXTRACT:**
```
29 stale critical tasks (all Sep 11, 6 days old)
4 monitoring tables dropped from public schema
2h17m cron gap (since Sep 16 18:29)
```

**TRAINING TARGET:** Classifier detecting systemic vs isolated infrastructure failures

**IMPACT:** Teaches Penny to spot cascading failure patterns.

### 7. ContactVerificationPredictor Training Data

**FROM:** people.emails (separate from other tables)

**CONTENT:** Verification gap analysis

**SAMPLE EXTRACT:**
```
people.emails: total ~8M, 4,620,092 with NULL holehe_status (57% unverified)
people.emails: 143 with validation_status=valid (0.001%)
```

**TRAINING TARGET:** Probability classifier predicting email verification likelihood from acquisition metadata

**IMPACT:** Focuses verification effort on the 0.001% that matter.

## New Adapter Priority (Sep 17)

1. **Penny-SourceHealthClassifier** (NEW) — 11 dead sources with explicit failure modes. Directly saves crawl budget. Train on Node Echo.
2. **Penny-EnrichmentYieldPredictor** (NEW) — per-method yields. Teaches Penny which enrichment methods actually produce contacts. Train on Node Echo.
3. **Penny-ContactRoutingValidator** (NEW) — junction table routing failure. Root cause of 0.001% verification. Train on Node Echo.
4. **Penny-EnrichmentQueueHealthClassifier** (NEW) — STALLED vs SLOW vs OK from queue metrics. Train on Node Echo.
5. **Penny-ContentReadinessClassifier** (NEW) — 110 ready vs 12 drafts vs 0 published. Unblocks biggest bottleneck. Train on Node Echo.
6. **Penny-SystemHealthClassifier** (NEW) — cascading infrastructure failure patterns. Train on Node Echo.
7. **Penny-ContactVerificationPredictor** (NEW) — 8M emails, 4.6M unverified, 143 valid. Train on Node Echo.
8. **Penny-SourceRanker** (carry) — still highest value; now better trained with source-health labels.
9. **Penny-PlatformNormalizer** (carry) — still prerequisite for social adapters.
10. **Penny-NameValidator** (carry) — still immediately trainable.

## Hardware Note (Updated)

All Sep 17 adapters fit on Node Echo RTX 3060 (12GB) sequentially. Penny-HallucinationSuppressor, Penny-DealScorer, Penny-EntityExtractor, Morpheus-ModelScout, and Morpheus-ContactFusion remain on K11 Alpha RX 780M (16GB).