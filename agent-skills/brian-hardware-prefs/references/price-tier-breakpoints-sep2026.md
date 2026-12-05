> **DEPRECATED 2026-10-04:** DeepSeek 150B / Colibri removed from k11-alpha per Brian decision 150b-off-alpha-1004. Sonic (Qwen3.6-35B-A3B, qwen-a3b :11439) is now the default local LLM. This doc is preserved for historical reference.

# Price-Tier Breakpoints & Full-System Costing (Sep 2026)

Sourcing breakpoints are computed by CODE + DB, never hard-coded in skills. Scripts
(all under `/home/dealsdesk/scripts/`):
- `breakpoint_engine.py` — full-system cost + crossover per tier (queries `price_reference`)
- `turnkey_policy.py` — turnkey/barebones/no-SSD/RAM-floor rules (`is_wanted()`)
- `model_ram_requirements.py` — model → RAM (fleet residency + Colibri streaming; `required_ram_gb()`)
- `ingest_picclick_prices.py` — persist PicClick street prices to `price_reference` (source=picclick)

## Methodology lessons (hard-won Sep 2026)

1. **Complete servers are quoted bare.** "dual-6240, 32GB" = chassis + CPUs + RAM, NOT a
   bootable box. To reach "fully bootable runnable," add RAM-to-target (if listed RAM < target),
   a boot SSD, and drive caddies. Never present a server's headline price as if it boots.
2. **Present turnkey, never the barebones headline.** The cheapest listing is usually
   "no RAM / no SSD" = rejected outside a RAM/SSD-harvesting scenario. Run every candidate
   through `turnkey_policy.is_wanted()` before presenting; a bare chassis is NOT the deal.
3. **Full in-RAM residency ≠ Colibri streaming.** Colibri 16-64GB figures = SSD-streaming
   (active experts only). Always-in-RAM = FULL weight: 284B→~192GB, 405B→~256GB, 744B→~448GB,
   2.8T→~1.5TB. Don't cap RAM at the 96GB named-fleet ceiling — big-MoE tier = 512GB-1TB boxes.
4. **MoE = capacity-bound, not bandwidth-bound.** GLM-5.2 / MiniMax / Kimi / DeepSeek read only
   active experts per token, so the dual Gold 6240 (~240 GB/s) is fine; EPYC's bandwidth premium
   is wasted on them. EPYC wins only for DENSE big models (405B), where every token reads the
   full weight.

## Sourcing sweet spots (relative — dollar figures live in the DB, run the engine)

- E5-v4 + Supermicro X10SRL-F: cheapest ACCEPTABLE 64GB (24/7-rated board).
- Gold 6240 complete rackmount (bootable 64GB): the sweet spot — 36C/12ch dual-socket.
- EPYC 7402P: bandwidth ceiling, but the SP3 board is the priciest DIY tier.
- DDR4 ECC RDIMM is the dominant line item in any 64GB+ node (verify current price — it spiked ~3× vs Aug).
