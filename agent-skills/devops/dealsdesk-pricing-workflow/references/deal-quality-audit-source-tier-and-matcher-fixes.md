# Deal-Quality Audit: Source-Tier Weighting + Matcher Fixes (Sep 2026)

Follow-on to `references/deal-quality-audit-and-reference-rebuild.md`. Captures the
"keep fixing" pass that made the `price_reference_clean` rebuild trustworthy and the
canonical classifier safe for auto-writing `market_value`.

## Source-tier weighting (sold > estimate > REJECT active-listing)

`price_snapshot_log.source` splits into three trust tiers. Classify every source string:

| Tier | Signal | Meaning | Use |
|------|--------|---------|-----|
| 1 (gold) | contains "sold" or "completed" — "eBay sold/completed", "ebay-sold", JSON `"sold_weighted_median"` | actual transaction price | prefer |
| 2 (estimate) | "Gemini Pro", "Core 4 Solutions", "supplier_inventory", "ResalePrices", "sourcing_price_history" | wholesale / LLM estimate | fallback only |
| 3 (REJECT) | "eBay Browse API" WITHOUT "sold", "BIN", "live", "ask", "hierarchy estimate", "China sellers", "individual listings", "product page", "fallback" | ACTIVE listing / asking price — systematically inflated | never |

Rebuild rule (`rebuild_price_reference.py`): per `(component_type, canonical_key)`
group, use the tier-1 median if ANY tier-1 sample exists; else tier-2 median; DROP
groups whose only samples are tier-3.

Proof the tiering matters: "RTX 4060 Ti 16GB" was $724.37 (12 "eBay Browse API"
active samples) but $380 (sold/completed). Without rejecting tier-3, the clean table
over-valued 4060 Ti, 32GB DDR5 (→$420 instead of ~$150), 2TB NVMe (→$381), etc.

## New classifier pitfalls (all observed live)

- **SSD vs HDD**: "SATA" alone does NOT mean HDD. "870 EVO 4TB SATA SSD" is an SSD.
  SSD indicators (`ssd`, `nvme`, `m.2`, `u.2`, `evo`, `optane`, `990 pro`, `980 pro`,
  `970 evo`, PM9/P4510/P5520) take PRECEDENCE over bare `sata`/`sas`/`hdd`. Only fall
  to `hdd` when no SSD indicator is present.
- **GPU "Ti"/"Super" suffix**: "RTX 4060 Ti" ≠ "RTX 4060" — different cards, different
  prices. Capture the suffix: `rtx\s*\d{4}(?:\s*ti|\s*super)?`. (GTX already had it.)
  Without it, the 4060 Ti's price pollutes the 4060 key.
- **"mobile" = laptop GPU chip, not desktop card**: "RTX A2000 Mobile" is a BGA chip
  (~$150), not the desktop A2000 ($630). Guard in `gpu_keys`:
  `if re.search(r'\bmobile\b', t): return []`.
- **Full system vs single component**: "Gaming PC | RTX 3060 Ti", "Acer Nitro RTX 4060",
  "High Performance PC | RTX 2060 SUPER", "…Windows", "Dell Precision 3620" are COMPLETE
  MACHINES — never price as a single GPU/CPU. A `FULL_SYSTEM_PAT` (`gaming|pc|windows|
  win11|nitro|omen|legion|rog strix|thinkpad|latitude|elitebook|chromebook|macbook|
  optiplex|elitedesk|prodesk|precision \d|poweredge|proliant|workstation|sff|mini pc|nuc|
  barebone|aio`) → classify 'system', and the pricing block skips `item_class == 'system'`.
  Do NOT add bare `desktop`/`laptop` — they collide with "desktop RAM" / "laptop memory"
  form-factor descriptors (RAM listings would be wrongly unpriced).
- **Multi-capacity dropdown**: "250GB 500GB 1TB 2TB 4TB 8TB" (≥3 distinct capacities) is
  a multi-variation listing whose price is for ONE capacity. Classify 'lot', skip pricing.
- **Multiplication sign "×" (U+00D7) ≠ ASCII "x"**: "2× EPYC 7302" is a quantity. The
  `\b` assertion does NOT fire after "×" (non-word char, no boundary to a following
  space). Use `\b\d+\s*[x×](?![a-z])` (negative lookahead) instead of `(?:\s*\d|\b)`.
- **Fractional TB**: "1.6TB" → `strip()` drops the dot → "16tb" collides with 16TB.
  Skip any capacity containing '.'.
- **typo_sniper title suffix**: eBay typo-sniper titles embed the search term after a
  separator ("…16GB… for sale — ddr4_ecc_32gb typo snipe @ $20"). Strip from
  " for sale" / "—" / " - " onward BEFORE classification, else the search term pollutes
  extraction (a real 16GB module was matched to the "ddr4_ecc_32gb" $165 reference).

## Safe-correction discipline (rollback story)

- Take a full backup of mutable columns (`market_value`, `status`, `discount_pct`,
  `excluded_reason`, `deal_notes`, …) BEFORE any source update, so every change is
  reversible via one `UPDATE ... FROM backup`.
- First attempt auto-wrote 402 rows and corrupted a full "RTX 5080 + Ryzen 9800X3D" PC
  to $116 (partial RAM-only sum). ROLLED BACK all 402; then re-applied only unambiguous
  cleanups: 7 dropdown-scam exclusions, 55 small-part `market_value` clears, 70
  single-component MV fixes (after the matcher fixes above made them safe).
- Tag every correction in `deal_notes` (`audit-MV-fix`, `small part, cleared`,
  `dropdown scam excluded`) so changes are greppable and individually reversible.
- Combo pricing guard: write a combo MV only when EVERY component is priced; otherwise
  set `reference_mv = NULL` + flag `partial_combo_missing`, never auto-value a partial sum.

## Concurrency note

The live `dealsdesk_agent.py` runs continuously and writes `marketplace_listings`
concurrently. Audit corrections interleave with agent writes — do NOT assume a quiet
table; the `deal_notes` markers are what make your own changes identifiable in the diff.
