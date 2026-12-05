# K11-Alpha 780M Inference Dedication Protocol

## Decision Summary (July 11, 2026)
K11-Alpha will be dedicated 100% to AI inference on 780M parameter model (llama3.2-vision). All other workloads must relocate.

## Current Load (July 11, 2026)
- **Training:** 446% CPU (altair-brain, Gemma 4 12B LoRA)
- **DB Queries:** 11 concurrent SELECT on people_unified
- **Scrapers:** msv-verify, vera-enrich, holehe-social-finder
- **Services:** ollama, redis, anythingllm, dealsdesk, 100+ crons

## Migration Priority
1. **Training → EVO-X2** (CONFIRMED $1,499 purchase)
2. **Scrapers → KVM slices** ($1-3/mo disposable instances)
3. **DB → R740XD** (Pending DDR4 validation)
4. **A2A hub → Node Zero or new VPS** (static IP decision)

## Model-Fleet Mapping (Post-Migration)
| Node | Purpose | Models | Memory Plan |
|------|---------|--------|-------------|
| K11-Alpha | 780M inference ONLY | llama3.2-vision | 780M alone (~8GB) |
| EVO-X2 | Training | Gemma 4 12B LoRA | 128GB included RAM |
| M6 Ultra | Secondary inference | GLM 4.7, GPT-OSS 20B | Socketed DDR5 |
| DDR3 nodes | Triage tasks | Qwen 2.5 7B | 16GB each sufficient |

## DDR5 Memory Inflation Hedge (July 2026)
- "Memflation" - AI consuming >60% of DRAM supply
- DDR5 prices locked until 2028
- Buy complete systems (EVO-X2) that include RAM
- Avoid buying RAM separately until 2028

## A2A Hub Status
Hub runs on Node Zero (Hostinger VPS) at port 18087. 9 agents active. Hub has internal error on message/send (string/int comparison bug - needs fix).

## KVM Slice Procurement Pattern
- **Pricing:** $1-3/mo for geo-diverse disposable instances
- **Use case:** Scrapers that get banned, temporary workloads
- **Pattern:** 5x KVM slices = $15/mo vs $200+ for dedicated server