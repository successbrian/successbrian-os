# Question Categories for R1 Training

## Core Focus Areas (Rotate Each Batch)

1. **Lead Pipeline Data**
   - searxng_queue vs searxng_raw backlog analysis
   - Enrichment rate and bottleneck identification
   - Scout cadence and platform rate limits
   - Conversion funnel missing data

2. **Agent Conversations**
   - Scout behavior patterns (oliabo-edina has 16,533 sessions)
   - High-signal vs low-signal interactions
   - Tool use patterns for training data extraction

3. **AnythingLLM Document Store**
   - Knowledge sprawl (3,592 docs, only 13 in searxng_queue)
   - Missing workspace organization
   - Business template agent patterns

4. **Infrastructure Patterns**
   - Hardware procurement thresholds ($50-800 machines)
   - Training precision settings (bfloat16 vs float16)
   - Cross-machine checkpoint sharing
   - A2A hub vs PostgreSQL messaging

5. **Business Strategy**
   - MLM affiliation analysis (21 records in 1.77M people)
   - MemoryPlace funnel alignment
   - Content creator model seeding
   - Event attendee scraping prioritization

## Key Questions That Repeated Across Batches

- What makes a machine "worth buying" - answer with specific CPU/RAM/GPU minimums
- Should enrichment throttle upstream vs downstream - detect bottleneck type
- GRPO timing - after QLoRA completes, before deployment
- Training format - single-shot vs conversational for inference
- Model consolidation - which specialists absorb into R1

## Observed Pipeline Disconnects

- `routed_to_36` backlog (261 items) processed by Qwen 36b-a3b but node may be offline
- `delivery failed: no delivery target resolved for deliver=origin,all` - A2A registration needed
- `enrichment_queue` empty while 163,928 leads_raw exist - Vera enrichment path unclear
- A2A hub last handshake April 24 (2+ months stale) - communication shifted to PostgreSQL