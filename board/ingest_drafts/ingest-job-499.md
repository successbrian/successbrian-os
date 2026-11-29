# Ingest draft — job 499 (2026-11-22T04:10:53)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=499 captures=[2772] usage={'prompt_tokens': 822, 'completion_tokens': 450, 'total_tokens': 1272, 'model': 'penny'}
GAMMA: not fired (no flags, no decisions — sweep stands alone)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 2772
FACTS:
- ROLE/PLATFORM-FIT SCORING: an M40 sighting's value depends on destination — capacity tier on a maxed DDR3/X79 host (high at $90), the Shakespeare pair (need #44), or X99/Xeon Scalable (low — those hosts' memory systems make 24GB/288GB/s a rounding error, and they can feed better cards). Score sightings with a platform-fit tag, not price alone.
- TARGETS ARE DESIGNS: need #44's $191 target was set under October knowledge ($165-210 market); the live $90.99 listing is a changed fact — targets should carry their knowledge date and re-derive when the market moves materially, per Brian's rules-vs-designs doctrine (2026-11-20).
- POWER MODEL CORRECTION: M40 firmware Min Power Limit is 180W (Microway nvidia-smi dumps, 24GB + 12GB) — 150W via -pl is impossible on stock firmware; fix build/PSU math that assumed 150W. Working draw in a capacity role is ~20W class (17.24W in a real dump).
- PER-GB GUARD SCOPE: the M40-vs-V100 $/GB comparison (built 2026-10-30, QA 355/356) is valid only within the same role — V100 $/GB buys VRAM-resident performance a DDR3 host cannot use; M40 $/GB buys capacity a Scalable host does not need.
- COST BASIS VERIFIED: Brian's owned M40 = $130.12 total charged (eBay order 08-14918-85355, ai_compute_depot, ordered 2026-07-18, delivered
DECISIONS:
- NONE
PEOPLE:
-

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #2772 — 2026-11-22T04:10:53

**INTEL FOR DEALSDESK - M40 platform-fit valuation + 180W power floor + verified cost basis (Brian, 2026-11-20)** (capture #2772)
- ROLE/PLATFORM-FIT SCORING: an M40 sighting's value depends on destination — capacity tier on a maxed DDR3/X79 host (high at $90), the Shakespeare pair (need #44), or X99/Xeon Scalable (low — those hosts' memory systems make 24GB/288GB/s a rounding error, and they can feed better cards). Score sightings with a platform-fit tag, not price alone.
- TARGETS ARE DESIGNS: need #44's $191 target was set under October knowledge ($165-210 market); the live $90.99 listing is a changed fact — targets should carry their knowledge date and re-derive when the market moves materially, per Brian's rules-vs-designs doctrine (2026-11-20).
- POWER MODEL CORRECTION: M40 firmware Min Power Limit is 180W (Microway nvidia-smi dumps, 24GB + 12GB) — 150W via -pl is impossible on stock firmware; fix build/PSU math that assumed 150W. Working draw in a capacity role is ~20W class (17.24W in a real dump).
- PER-GB GUARD SCOPE: the M40-vs-V100 $/GB comparison (built 2026-10-30, QA 355/356) is valid only within the same role — V100 $/GB buys VRAM-resident performance a DDR3 host cannot use; M40 $/GB buys capacity a Scalable host does not need.
- COST BASIS VERIFIED: Brian's owned M40 = $130.12 total charged (eBay order 08-14918-85355, ai_compute_depot, ordered 2026-07-18, delivered

## Proposed record updates (apply only after verification)
- none proposed by this sweep
