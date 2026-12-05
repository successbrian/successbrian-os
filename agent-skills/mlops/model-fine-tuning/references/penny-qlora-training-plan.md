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

| Adapter | Task | Training Data | Priority |
|---------|------|---------------|----------|
| Penny-Scraper | Extract names/businesses from web pages | Web scrape data (nashville, chicago, etc.) | 1 (primary) |
| Penny-Social | Extract handles/connections from profiles | `social_extraction_train.json` (adapted) | 2 |
| Penny-Scoring | Score leads for pipeline placement | `lead_scoring_train.json` (adapted) | 3 |
| Penny-Hotspot | Geographic lead concentration analysis | `hotspot_analysis_train.json` | 4 |
| Penny-Intelligence | Deep discovery / accidental ineligibility | To be defined | 5 |

### Shared Base Model
- All adapters load on top of Qwen 2.5 7B Q6
- Only LoRA weights differ between adapters
- Switch adapters at inference time depending on task
- Multiple adapters can run simultaneously if VRAM allows

## Research Tasks (Start 8am)

### 1. Training Data Audit
- [ ] Inventory existing labeled data
- [ ] Determine format needed: input (raw HTML/text) → output (structured JSON)
- [ ] Estimate data volume needed: 500-2000 labeled examples minimum
- [ ] Identify gaps in existing data

### 2. Hardware & Infrastructure
- [ ] Confirm RTX 3060 12GB availability on Node Echo
- [ ] Check Unsloth version compatibility with Qwen 2.5 7B
- [ ] Verify PEFT 0.19.1 + TRL 0.24.0 support for QLoRA
- [ ] Estimate VRAM budget for training

### 3. Training Configuration
- [ ] Research optimal QLoRA hyperparameters for 7B extraction
- [ ] Choose quantization config
- [ ] Determine training framework: Unsloth or raw PEFT+TRL

### 4. Data Preparation
- [ ] Create training format template
- [ ] Write data cleaning script to normalize existing scraped data
- [ ] Create train/validation split (80/20)
- [ ] Write data augmentation script for edge cases

### 5. Training Execution Plan
- [ ] Write training script using Unsloth + PEFT
- [ ] Set up training run on Node Echo (RTX 3060)
- [ ] Monitor VRAM usage during training
- [ ] Set checkpoint frequency
- [ ] Define validation metrics

### 6. Integration Plan
- [ ] Define adapter output format for Penny pipeline
- [ ] Write integration script to load adapter at inference time
- [ ] Test adapter with Penny batch workflow
- [ ] Validate against Stage 2 (intelligence discovery) requirements
- [ ] Document adapter usage for DealsDesk

## Acceptance Criteria
- Adapter extracts names and businesses with >85% accuracy
- Classification (person vs. business) >80% accuracy
- Training completes on RTX 3060 12GB without OOM
- Adapter integrates into existing Penny batch pipeline
- Stage 2 (intelligence discovery) sees improved input quality

## Open Questions
- How many labeled examples do we have? Need 500-2000 minimum.
- What's the secondary processor model? Does it also need a QLoRA adapter?
- Does DealsDesk need to procure additional GPUs for training infrastructure?
- Should we train separate adapters for different extraction tasks?

## Status
- Research started: 8am today
- DealsDesk handles compute procurement
- Altair + Brian orchestrate and execute