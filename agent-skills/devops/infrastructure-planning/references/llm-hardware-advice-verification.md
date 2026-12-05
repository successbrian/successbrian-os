# Verifying External LLM Hardware Recommendations (Aug 26, 2026)

Trigger: Brian pastes a Gemini/LLM hardware-buying recommendation and asks "does this jive
with dealsdesk pricing?" — or any time an external LLM proposes node purchases.

## The two failure modes (seen live)

1. **Stale pre-surge memory pricing.** LLMs quote 2024/early-2025 RAM prices, before the
   2026 AI-memory surge. Concrete example: Gemini said "32GB DDR4 SODIMM ~$55" — real used
   price in `dealsdesk.price_reference` is $110-140. It also implied DDR5 SODIMM at ~$90-110
   when 64GB kits are $750-850. ALWAYS cross-check RAM/NVMe against the DB, never repeat the
   LLM's number.

2. **Node-role conflation.** LLMs pitch mini PCs to "run Hermes + n8n + PostgreSQL + Python
   workers" — i.e. they treat mini PCs as AGENT nodes. The finalized Aug 25 topology separates
   them: AGENTS live on DL380-1/2 (servers), mini PCs (K11/Aoostar/F2) are INFERENCE-ONLY.
   Before endorsing "buy a swarm of mini PCs as agent nodes," check the topology.

3. **Spec hallucination + soft-cap/hard-cap conflation (Sep 2026).** Gemini invents obscure
   Chinese mini-PC models (claimed "BOSGAME P4 Ryzen 5700U + dual 2.5GbE" — no such SKU in our
   DB or on their site), then "corrects" itself when challenged (5700U→5825U, "the SATA bay was
   a hallucination"). A twice-corrected answer is STILL unverified — every revision is a fresh
   hallucination until confirmed against the vendor's live page. Treat all LLM mini-PC specs as
   *leads to check*, never as answers.
   **Soft-cap vs hard-cap:** Gemini conflates the CPU's theoretical max with the manufacturer
   listing. Live example: Gemini said "PELADN WO4 5600H = 64GB official spec," but PELADN's own
   page says "up to 32GB." Truth is layered — the Ryzen 5 5600H (Cezanne) IMC *supports* 64GB
   DDR4-3200, but PELADN only validates/warranties 32GB. THREE tiers to always distinguish:
   (1) CPU IMC theoretical max, (2) manufacturer BIOS/spec-sheet listing, (3) community-confirmed.
   Tier 1 is NOT the answer to "how much RAM can I safely install."

## Verification recipe

1. `SELECT component_name, avg_price, min_price, max_price, source, fetched_at FROM dealsdesk.price_reference WHERE component_name ILIKE ...` — get the real number.
2. Compare each LLM price claim against the DB. Flag >25% gaps (same rule as Gemini-vs-Gemini cross-check).
3. Map the recommended hardware to a ROLE in the finalized node topology before repeating it.
4. **For RAM ceiling / CPU capability disputes: verify against CPU-World (cpu-world.com)**, which
   lists the exact "Physical memory" and "Memory controller" line per chip. Then read the vendor's
   OWN product page for the BIOS/listing cap. Never trust the LLM's number for either. Live refs:
   Picasso (3500U/3501U) = hard 32GB cap @ DDR4-2400; Cezanne (5600H/5700U/5825U) = 64GB DDR4-3200
   silicon, but manufacturers often list only 32GB.
5. Present: "jives / doesn't jive" + the real DB numbers, and call out role conflation explicitly.

## Durable hardware facts surfaced during this hunt (Sep 2026)

- **Dual 2.5GbE + DDR4-3200 + 64GB only exists in the NAS/industrial/router tier.** Consumer
  mini PCs (Beelink SER5, Minisforum UM-series) are single-NIC. The combo lives in NAS hybrids
  (AOOSTAR R7 $289 / WTR Pro $379, 5825U) or fanless firewall boxes (Topton/CWWK) or ITX NAS
  boards (Topton N21 5825U ~$235 board-only). Point Brian here first when he asks for it.
- **BGA (soldered-CPU) NAS towers have ZERO PCIe slots.** The 5825U is BGA1140/FP6 — soldered,
  no socket, no PCIe x16. Can't add a 10GbE NIC, GPU, or HBA later. If PCIe expansion matters,
  the answer is an ITX board (Topton N21) or a socketed platform (E5-2650), NOT a NAS tower.
- **Linux SATA ALPM CRC caveat (AOOSTAR 5825U NAS).** Documented on the Amazon listing: "may
  cause CRC errors on certain drive bays" under sustained Linux load. Fix = one udev rule
  (`ACTION=="add", SUBSYSTEM=="scsi_host", ATTR{link_power_management_policy}="max_performance"`)
  + `udevadm control --reload-rules && udevadm trigger`. Standard ALPM fix, not vendor voodoo,
  but "certain bays" wording means not fully root-caused. For 24/7 fleets: apply the rule AND
  keep critical data on NVMe/network so a residual SATA failure only hits cache/OS.
- **DDR4 SODIMM real value vs Amazon anchor:** single 16GB DDR4-2400 SODIMM = $25-35 new /
  $15-25 used, but Amazon third-party sellers list it at $85-90 (single-stick markup). Brian's
  "strip one to fill the other" RAM-consolidation plan is a BUILD move, not resale arbitrage —
  evaluate it on what it saves him, not on resale value of the pulled stick.

## Verified reference points (Aug 2026, from dealsdesk.price_reference)

- 7840HS 780M mini-PC barebones: $350-380 (GMKtec K6, BOSGAME P3, UM790 Pro) — eBay BIN.
- GMKtec K12 (H255/780M) barebone: $379.99; M6 Ultra (760M): $269.99; EVO-X1 32GB/1TB: $1,149.99.
- 64GB DDR5 SODIMM kit (2x32GB): $750-850 (surge). 128GB kit: $1,349.99 new.
- 32GB DDR4 SODIMM (2x16GB): $110-140 used. 2TB NVMe: $100-160.
- A pre-configured 8845HS mini PC at $550-600 is often CHEAPER than barebone + DDR5 SODIMM DIY
  during the surge — pre-configured is the right default, matching Brian's rule.

## Note

This belongs as a bullet in infrastructure-planning SKILL.md "User Preferences (CRITICAL)" but
was captured as a reference due to a read-before-write guard. Promote to SKILL.md on next curator pass.
