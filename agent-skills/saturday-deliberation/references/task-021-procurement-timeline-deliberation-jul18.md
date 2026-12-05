# Task 21 Deliberation — Procurement Timeline (July 18, 2026)

## Task Summary
**ID**: 21 | **Category**: infrastructure | **Priority**: P10
**Topic**: Procurement timeline for DDR5 server (R7625/EPYC 9554) 90-day lead, GPU node (RTX 3090/4090 24GB) 30-day, M6 Ultra 48GB 14-day, EVO-X2 96GB 14-day. Budget: $18-25K DDR5 + $2-3K GPU.

## Live Context at Deliberation Time
- **Hardware state**: Ryzen 9 8945HS / 92GB RAM / AMD iGPU only — **zero discrete GPU VRAM** for training
- **K11-Alpha**: 128GB DDR4, RTX 3060×4 — ONLY training-capable node in fleet
- **Training pipeline**: BLOCKED on GPU VRAM (Task 7)
- **Task 2 disagreement**: Altair/Gamma = buy DDR5 R7625 now; Lyra = defer, buy R740xd DDR4 now at ~$899
- **Task 4**: Memory inflation hedge recommends aggressive DDR5 procurement
- **procurement_planning.py**: Tracks pending devices/models/training jobs

## Agent Positions

### Lyra (Training Infrastructure Lead) — **DEFER DDR5, APPROVE GPU NOW**
**Confidence**: 85%
**Position**: 90-day DDR5 lead is a capital trap. GPU node is the actual blocker.
**Key arguments**:
- $20-28K locked for 90+ days with zero operational return
- Training pipeline blocked TODAY on GPU VRAM — that's the 3am pager
- R740xd DDR4 at $899 (24-48hr delivery) provides immediate CPU training/inference offload
- GPU node: RTX 3090 24GB used ~$800-1000 each, need 2-3 for 48-72GB pool = $2-3K, 30-day lead
- M6 Ultra / EVO-X2 bundles = vendor lock-in at inflated DDR5 pricing — revisit Q1 2026
- DDR5 spot pricing ~$3.50-4.50/GB, wait for <$2.50/GB before committing PO

**Action items**:
1. APPROVE GPU node procurement immediately (eBay/ServerMonkey, 30-day SLA)
2. DEFER DDR5 R7625 — place non-binding RFQs with 2-3 vendors (xByte, ServerMonkey, STH) for pricing intelligence only
3. BUY R740xd DDR4 now ($899) for CPU offload capacity
4. Assign Lyra watchdog to GPU delivery with Day 21 auto-alert

### Altair (VP Infrastructure) — BUY DDR5 NOW
**Confidence**: HIGH (from Task 2)
**Position**: Memory inflation hedge (Task 4) justifies aggressive DDR5 procurement. 90-day lead means order now for Q4 readiness.
**Key arguments**: 
- DDR5 prices projected to rise through 2028
- R7625/EPYC 9554 is the right platform for 30-model Gemma 4 fleet
- Lock in pricing now before further inflation

### Meghan-Gamma (CEO) — REVENUE FILTER
**Confidence**: MEDIUM
**Position**: Every infra dollar must trace to revenue in 30 days. GPU node = unblocks training = model improvements = revenue. DDR5 server = speculative capacity.
**Decision**: Approve GPU, defer DDR5 until revenue path proven.

## Consensus
**Partial**: GPU node approved (all agents). DDR5 server deferred (Lyra + Meghan vs Altair). R740xd DDR4 approved as immediate bridge.

## Bottleneck Identified
**Single point of failure**: No GPU node = no training = no model improvements = revenue stall. 90-day DDR5 lead time creates $20K+ capital lock with zero operational return for 3+ months.

## Evidence Trail
- `hardware_state.py` output: Ryzen 9 8945HS / 92GB RAM / AMD iGPU only
- `tasks.json` Task 2: R740xd $899 vs R730XD upgrade path
- `tasks.json` Task 4: Memory inflation hedge → aggressive DDR5
- `procurement_planning.py`: Pending training jobs with zero GPU capacity
- Budget: $18-25K DDR5 + $2-3K GPU = $20-28K vs $3.4K immediate unblock

## Procurement Plan Generated
```json
{
  "gpu_node": {"status": "APPROVED", "budget": "$2-3K", "lead_days": 30, "vendor": "eBay/ServerMonkey", "spec": "2-3x RTX 3090 24GB"},
  "r740xd_ddr4": {"status": "APPROVED", "budget": "$899", "lead_days": 1-2, "vendor": "xByte/ServerMonkey"},
  "r7625_ddr5": {"status": "DEFERRED", "action": "RFQ only (non-binding)", "vendors": ["xByte", "ServerMonkey", "STH"], "price_target": "<$2.50/GB"},
  "m6_ultra_evo_x2": {"status": "DEFERRED", "reason": "Vendor lock-in at inflated DDR5 pricing", "revisit": "Q1 2026"}
}
```

## Follow-up Actions
- [ ] Lyra watchdog: GPU node delivery tracking (alert Day 21 if no tracking)
- [ ] Place R740xd order today
- [ ] Send RFQs for R7625 pricing intelligence
- [ ] Revisit DDR5 procurement decision at next Saturday deliberation (Jul 25)