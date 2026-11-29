# Ingest draft — job 957 (2026-11-27T17:21:00)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=957 captures=[3594, 3595, 3596, 3597] usage={'prompt_tokens': 488, 'completion_tokens': 122, 'total_tokens': 610, 'model': 'penny'}
GAMMA: not fired (no flags, no decisions — sweep stands alone)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 3594
FACTS:
- NONE
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-27 — report date
- 2026-10-25 — Brian's ruling date
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

=== CAPTURE #3594: AI drop vs consumer/prosumer pricing: verdict NO (Nov 27 research) ===
CONTEXT: Filed by Muse (chat INTEL dump to the Intel Bridge — research result from a Brian-requested lookup, Brian's ruling 2026-10-25) at 2026-11-27 14:49 CST. Deep research verdict (2026-11-27, report ~/workspace/research_notes/ai-drop-consumer-prosumer-pricing-20261127-2046/report.md): the Nov 2026 AI correction is a price-of-risk event (equities, CDS, loan underwriting, one export-licence shock), NOT a volume event, and does NOT yet clear the bar to move consumer/prosumer pricing. Datacenter GPU volume is accelerating: JPR Q3'26 DC GPU compute shipments 3.75M units +29% QoQ; Nvidia Q3 FY27 DC reven
RAW:

## CAPTURE 3595
FACTS:
- videocardprices.com GPU price index (https://www.videocardprices.com/gpu-price-index/) (NONE)
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-27 (14:55 CST) (NONE)
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 3596
FACTS:
- llm_token_price_index_check = 0.6
- h100_rent_index_check = 3.07
- gpu_price_index = 168.4
- used_rtx3090_ask_median = 2200
- used_v100_32gb_ask_median = 1250
- used_a100_40gb_ask_median = 6509
- ddr5_16gb_spot = 60.33
- ddr4_16gb_spot = 76.62
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-27 — AI Bubble Graph daily price data pull
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 3597
FACTS:
- ai_bubble_collect.py on alpha (successbrian-os commit cc04451) gained a daily price pull filing under bubble:the-scarcity-stack: gpu_price_index (videocardprices, 168.4 on 2026-11-27)
DECISIONS:
- NONE
PEOPLE:
- Muse — what is now known
DATES:
- 2026-11-27 — what date
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #3594, #3595, #3596, #3597 — 2026-11-27T17:21:00

**AI drop vs consumer/prosumer pricing: verdict NO (Nov 27 research)** (capture #3594)

**New intel sources from the pricing dig: JPR, videocardprices, rackbites, TrendForce spot, 3DCenter** (capture #3595)
- videocardprices.com GPU price index (https://www.videocardprices.com/gpu-price-index/) (NONE)

**AI bubble daily price data pull 2026-11-27 (alpha collector)** (capture #3596)
- llm_token_price_index_check = 0.6
- h100_rent_index_check = 3.07
- gpu_price_index = 168.4
- used_rtx3090_ask_median = 2200
- used_v100_32gb_ask_median = 1250
- used_a100_40gb_ask_median = 6509
- ddr5_16gb_spot = 60.33
- ddr4_16gb_spot = 76.62

**New sources WIRED: daily price pull live in ai_bubble_collect.py (2026-11-27)** (capture #3597)
- ai_bubble_collect.py on alpha (successbrian-os commit cc04451) gained a daily price pull filing under bubble:the-scarcity-stack: gpu_price_index (videocardprices, 168.4 on 2026-11-27)

## Proposed record updates (apply only after verification)
- [ ] DATE (from #3594): 2026-11-27 — report date -> calendar / record
- [ ] DATE (from #3594): 2026-10-25 — Brian's ruling date -> calendar / record
- [ ] DATE (from #3595): 2026-11-27 (14:55 CST) (NONE) -> calendar / record
- [ ] DATE (from #3596): 2026-11-27 — AI Bubble Graph daily price data pull -> calendar / record
- [ ] PEOPLE (from #3597): Muse — what is now known -> people record
- [ ] DATE (from #3597): 2026-11-27 — what date -> calendar / record
