# QLoRA Training Plan Reference

## 📋 Plan Structure
The QLoRA training plan follows a 3-wave approach with clear priorities:

### Wave 1: Foundational Training (Start TODAY)
- Penny-DealScorer (Qwen 2.5 7B) - closes highest-value gap
- Penny-SourceHealthClassifier (Qwen 2.5 7B) - saves crawl budget
- Penny-ContentReadinessClassifier (Qwen 2.5 7B) - unblocks publishing
- Penny-ExecutionGapDetector (Qwen 2.5 7B) - learns revenue gap patterns

### Wave 2: Automation & Routing (After Wave 1)
- Penny-TaskRouter (MiniCPM5-2B) - routes tasks by type/size/priority
- Penny-ClaimRouter (MiniCPM5-2B) - automates lead assignment
- Penny-FreeModelScout (Morpheus) - maintains free-model intel

### Wave 3: High-Complexity Scoring (After execution gap closes)
- Morpheus deal-quality-scoring (Qwen 2.5 14B)
- Morpheus lead-quality-scoring (Qwen 2.5 14B)
- Penny-DealScorer (MiniCPM5-2B) - CPU-based testing

## 📊 Data Sources
- `extracted_items` (21,566 items, 0 deal_score) - primary source for DealScorer
- `people_unified` - for lead normalization
- `people_organizations` - for vendor_type canonicalization
- `public.second_brain` - for execution gap patterns
- `public.agent_dreams` - for source health patterns
- `public.opportunity_mine` - for arbitrage deals

## 🖥️ Hardware Allocation
- Node Echo RTX 3060 (12GB): Penny-DealScorer, ContentReadiness, SourceHealth, ExecutionGap, ClaimRouter
- K11 Alpha RX 780M (16GB): Penny-FreeModelScout, IntelLeadClassifier, 14B adapters
- CPU/Ollama: MiniCPM5-2B lead-tagging (first training step)

## ⚠️ Critical Blockers
1. Penny task queue empty - needs actual task execution before TaskRouter can train
2. DeepSeek balance instability - but Ollama/free models are safe
3. Revenue pipeline dead 7+ days - need execution data for gap detection
4. 5/5 action items FAILED Sep 18 - hardware arbitrage unexecuted

## 📅 Training Timeline
- **Day 1-3**: Train Penny-DealScorer on K11 Alpha (16GB)
- **Day 4-7**: Train Penny-ContentReadinessClassifier on Node Echo (12GB)
- **Day 8-14**: Train Penny-ExecutionGapDetector and Penny-SourceHealthClassifier
- **Week 3+**: Begin Wave 2 with Penny-ClaimRouter and Penny-FreeModelScout

## 📌 Key Metrics
- Deal-score coverage: 0% → target 100% (21,566 items)
- Content readiness: 0% published → target 100% (5 LPs)
- Revenue: $0 → target $1,000+ MRR
- Training throughput: 1-2 adapters/week on available hardware