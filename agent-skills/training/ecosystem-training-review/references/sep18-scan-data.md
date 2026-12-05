# Sep 18 Scan Data — Ecosystem Training Review

Session-specific data from the Sep 18, 2026 ecosystem scan.

## QLoRA Blueprint Registry (ecosystem_central.qlora_training_plans)

**7 complete blueprints, ALL status='planned' since Sep 15 — ZERO training started.**

| # | Model | Adapter | Task | Negative % | Priority | Status |
|---|-------|---------|------|------------|----------|--------|
| 1 | MiniCPM5-2B | lead-tagging | Multi-label campaign-topic association (Oliabo, Got Backup, RE, health, crypto, AI, life insurance, budget) | 35 | critical | planned |
| 2 | Qwen 2.5 7B | zero-hallucination-extraction | Extract value + exact_source_quote from scrapes (JSON schema + Python hard gate) | 35 | critical | planned |
| 3 | Qwen 2.5 7B | deal-triage | Classify marketplace listings buy/skip/hold | 30 | high | planned |
| 4 | Qwen 2.5 7B | lead-normalization | Normalize name/city/state from raw lead text | 30 | high | planned |
| 5 | Qwen 2.5 7B | spam-detection | Binary spam/not-spam on inbound leads | 40 | medium | planned |
| 6 | Qwen 2.5 14B | deal-quality-scoring | Score deal quality (grade + confidence) beyond binary triage | 30 | high | planned |
| 7 | Qwen 2.5 14B | lead-quality-scoring | Rank/grade leads for outreach priority (not just tag) | 30 | high | planned |

**Critical insight:** The plans are complete (model + task + dataset strategy + negative % + quality threshold). Three days have passed with zero execution. The blocker is EXECUTION, not planning.

## penny_task_queue Schema (ecosystem_central.penny_task_queue)

**0 rows** but schema confirmed:

| Column | Type | Notes |
|--------|------|-------|
| id | bigint | PK |
| task_type | text | NOT NULL |
| context_size | integer | NOT NULL, default 8192 |
| payload | jsonb | NOT NULL |
| priority | integer | default 0 |
| status | text | default 'pending' |
| created_at | timestamptz | now() |
| started_at | timestamptz | |
| completed_at | timestamptz | |
| worker_id | text | |
| result | jsonb | |
| error | text | |

**Indexes:** `idx_penny_queue_pending` (status, context_size, priority DESC, created_at), `idx_penny_queue_worker` (worker_id WHERE status='processing')

**Training modality:** Process-tracing (task_type → worker_id → result chains), not just classification. Teaches Penny to predict the correct worker and context size for any task.

## Content Pipeline (public.content_queue, Sep 18)

**22 items total:**
- 5 ready_for_review (landing pages: Run AI at Home, Automate Your MLM, Navy Vet Builds AI Empire, Flipping Hardware for Profit, Got Backup vs Dropbox)
- 17 draft (blog posts + daily articles)
- **0 published in 37 days**

**Pattern:** This is a readiness-to-publish decision problem, not a content generation problem. Train ContentReadinessClassifier + ExecutionGapDetector.

## Execution Gap (Sep 18)

- 848 deals graded + 5 landing pages ready + 17 verified hardware deals → **$0 revenue**
- 110 content pieces ready → **0 published in 37 days**
- 5/5 action items FAILED on Sep 18 (hardware arbitrage unexecuted)
- Revenue pipeline DEAD 6+ weeks (all 8 streams at $0 MRR)

**Pattern:** The gap between "ready" and "done" is a learnable classifier. Train Penny-ExecutionGapDetector to escalate blockers instead of producing orphan outputs.

## Model Tiering (Sep 18)

| Tier | Model | Adapters | Hardware |
|------|-------|----------|----------|
| Small | MiniCPM5-2B | lead-tagging | Node Echo RTX 3060 (12GB) or CPU/Ollama |
| Mid | Qwen 2.5 7B | zero-hallucination-extraction, deal-triage, lead-normalization, spam-detection | Node Echo (12GB) or K11 Alpha (16GB) |
| High | Qwen 2.5 14B | deal-quality-scoring, lead-quality-scoring | **K11 Alpha RX 780M (16GB) only** |

## Source Health (Sep 18, from agent_dreams + knowledge_bridge)

**ONLY working:** HN Show HN + GitHub commit email extraction (5/5 prospects found this way Sep 18)
**Confirmed dead:** Reddit 403, Twitter 401, Mastodon 403, HN profiles HTTP 500

## Hardware Note

All training uses Ollama/free models or K11 Alpha hardware. DeepSeek balance remains unstable (conflicting reports). No DeepSeek-funded training.
