# QLoRA Training Plan — Penny Scraping Adapter

## Target Model
- **Base:** Qwen 2.5 7B Q6
- **VRAM:** 12GB (RTX 3060)
- **Instance:** 1 per GPU
- **Mode:** Batch, prompt/clear/prompt/clear

## Architecture: Multiple Specialized Adapters

Penny will run multiple QLoRA adapters, each specialized for a specific task.
The base model (Qwen 2.5 7B Q6) stays the same; only the LoRA weights change.

### Planned Adapters

| Adapter | Task | Training Data | Priority | Notes |
|---------|------|---------------|----------|-------|
| Penny-Scraper | Extract names/businesses from web pages | Web scrape data (nashville, chicago, etc.) | 1 (primary) | Qwen 2.5 7B Q6, 12GB (RTX 3060) |
| Penny-Social | Extract handles/connections from profiles | `social_extraction_train.json` (adapted) | 2 | Qwen 2.5 7B Q6, 12GB (RTX 3060) |
| Penny-Scoring | Score leads for pipeline placement | `lead_scoring_train.json` (adapted) | 3 | Qwen 2.5 7B Q6, 12GB (RTX 3060) |
| Penny-Hotspot | Geographic lead concentration analysis | `hotspot_analysis_train.json` | 4 | Qwen 2.5 7B Q6, 12GB (RTX 3060) |
| Penny-Intelligence | Deep discovery / accidental intelligence | To be defined | 5 | Qwen 2.5 14B Q6 on K11 Alpha (16GB) or Qwen 3.6-35B-A3B Q6/Q8 on EVO-X1 (64GB UMA) |

### Hardware Allocation

| Machine | GPU | VRAM/UMA | Primary Model | Task |
|---------|-----|----------|---------------|------|
| Node Echo | RTX 3060 | 12GB | Qwen 2.5 7B Q6 | Extraction (Penny) |
| K11 Alpha | RX 780M | 16GB | Qwen 2.5 14B Q6 | Intelligence discovery (Oracle) |
| EVO-X1 | Radeon 8060S | 64GB UMA | Qwen 3.6-35B-A3B Q6 or Q8 | Advanced intelligence discovery |

### Intelligence Discovery Model Options

| Quantization | VRAM Needed | Fits 64GB UMA? | Quality |
|-------------|-------------|-----------------|---------|
| Q4 | ~17.5GB | ✅ Easy | Good |
| Q6 | ~26GB | ✅ Yes | Better |
| Q8 | ~35GB | ✅ Yes | Best |

Q6 is the sweet spot for EVO-X1 — 26GB fits comfortably with room for context and batching.

### Shared Base Model
- All Penny adapters load on top of Qwen 2.5 7B Q6
- Only LoRA weights differ between adapters
- Switch adapters at inference time depending on task
- Multiple adapters can run simultaneously if VRAM allows

## Research Tasks (Start 8am)

### 1. Training Data Audit
- [ ] Inventory existing labeled data:
  - `training_datasets/social_extraction_val.json`
  - `training_datasets/lead_scoring_val.json`
  - `training_datasets/hotspot_analysis_val.json`
  - `nashville_website_scrapes.json`
  - `chicago_scraped_leads.json`
  - `instagram_leads.jsonl`
- [ ] Determine format: instruction/input/output with extraction targets
- [ ] Count available examples per category
- [ ] Identify gaps (what data is missing)

### 2. Hardware & Infrastructure
- [ ] Confirm RTX 3060 available on Node Echo
- [ ] Check Unsloth, PEFT, TRL installed and compatible
- [ ] Estimate VRAM budget: ~8-10GB of 12GB (fits)
- [ ] Determine if training runs on Node Echo or needs separate machine

### 3. Training Configuration
- [ ] LoRA rank: 16 or 32
- [ ] Learning rate: 1e-4 to 5e-5
- [ ] Batch size: 4-8 (fits in 12GB)
- [ ] Epochs: 3-5 (avoid overfitting)
- [ ] Optimizer: AdamW or paged AdamW
- [ ] Gradient accumulation steps

### 4. Data Preparation
- [ ] Create extraction format template:
  - Input: raw HTML/text from a web page
  - Output: structured extraction of names, businesses, and classification
  - Example: "John Smith, CEO of Acme Corp" → `{"person": "John Smith", "business": "Acme Corp", "role": "CEO"}`
- [ ] Clean and normalize scraped data
- [ ] Create train/val split (80/20)
- [ ] Augment data if needed (paraphrasing, entity swapping)

### 5. Training Execution Plan
- [ ] Write Unsloth training script for Qwen 2.5 7B Q6
- [ ] Configure VRAM monitoring during training
- [ ] Set checkpoint frequency (every 100 steps)
- [ ] Define validation metrics:
  - Extraction accuracy (>85%)
  - Classification accuracy (>80%)
  - False positive rate (<10%)
- [ ] Set acceptance criteria before training starts

### 6. Integration Plan
- [ ] Define adapter output format for pipeline consumption
- [ ] Plan adapter switching logic at inference time
- [ ] Define fallback behavior if adapter fails
- [ ] Plan Stage 2 validation using Oracle (Qwen 2.5 14B Q6)

## Open Questions
- How many labeled extraction examples do we have?
- What's the secondary processor model for Stage 2?
- Does DealsDesk need to procure additional GPUs for training?