# Real Procurement Path — CPU/RAM First

## The Correct Order (Aug 2026)

The 6-MI50 Rome build is aspirational. The real path starts with what we can afford this week.

### Phase 1: CPU/RAM Nodes ($200-400 each)

**Purpose:** Offload models from K11-Alpha. Embeddings, Router, Speech, Vision can all run on CPU.
**Hunt:** Used office PCs (Dell Optiplex, HP EliteDesk, Lenovo ThinkCentre) with 32-64GB DDR4.

| Tier | Spec | Price | Runs |
|------|------|-------|------|
| Budget | 32GB DDR4, 256GB SSD, any i5 | ~$200 | Router + Embeddings |
| Mid | 64GB DDR4, 512GB SSD, i7 8th gen | ~$350 | Router + Embeddings + Vision |
| Good | 64GB DDR4, 1TB SSD, SFF | ~$400 | Above + light agent hosting |

### Phase 2: First GPU ($180-350)

One GPU unlocks Morpheus + Code + Vision at full speed. K11 freed for Shakespeare.
- MI50 32GB at $180 (Chinese) — best value, passive cooling needs server chassis
- RTX 3060 12GB at $200 (eBay US) — easiest, active cooling, desktop-friendly

### Phase 3: GPU Fleet ($1,000-2,500)

6x MI50 Rome — full fleet deployment. Only after Phase 1+2 prove the models deliver revenue.

## DealsDesk Auto-Hunt Rules

```
🥇 DDR4 office PCs, 4 RAM slots, $150-300 — immediate capacity
🥈 DDR4 RAM sticks, 16GB+, $15-25/stick — cheapest capacity
🥉 MI50 32GB under $200 — grab when they surface (supply is sporadic)
🏅 Server chassis with fan walls, $50-150 — future GPU homes

IGNORE:
  DDR3 systems — too old, not worth the power
  Under 16GB RAM — can't host models
  GPU under 12GB VRAM — can't run our fleet
  P100 16GB — too small
  EPYC 7001 (Naples) — Brian avoids this generation entirely
```

## What K11-Alpha Runs Today (no purchases needed)

```
Penny (7B)        4.7GB  RTX 3060  ✅
Morpheus (14B)    9.0GB  RTX 3060  ✅ Ready
Embeddings        274MB  CPU        ✅
Router (1.5B)     986MB  CPU        ✅ Ready
Vision (E4B)      9.6GB  CPU/3060   ✅ In Ollama
Code (32B)        19GB   CPU/96GB   ✅ In Ollama
Shakespeare (70B) 42GB   CPU/96GB   ✅ In Ollama
Prometheus (26B)  17GB   CPU/96GB   ✅ Base in Ollama
Speech (piper)    ~1GB   CPU        Not installed
```

9 of 10 models run on hardware we already own. The bottleneck isn't hardware — it's wiring models to jobs.
