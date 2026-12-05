# PicClick component & server sourcing scanner

Companion to `references/picclick-seller-guard.md` — read that first for the
shared `seller_blacklist`, the `lasturl`-cookie 403 fix, and the title-only vs
`v1|variant` dropdown-detection parity trap. This file covers the SOURCING
scanner that pulls components and Gen8/9/10 rack servers from PicClick and
classifies them.

## Implementation
- `/home/dealsdesk/scripts/picclick_component_scraper.py` — queries RAM/HDD/SSD/
  NVMe/CPU/GPU + HP/Dell Gen8/9/10 servers; extracts title/price/seller/item id;
  skips blacklisted sellers; classifies component + server generation; writes
  `marketplace_listings` with `source='picclick'`. Dry-run by default; `--insert`
  to write; `--report` to view. Reuses `picclick_seller_guard.py` for transport
  (cookie-jar opener) + blacklist.

## Price extraction
Detail page exposes `<meta itemprop="price" content="40.00">` (preferred);
fallback is the title's `$NN.NN - PicClick` suffix.

## Component vs server classification (order matters)
Server titles mention component keywords ("No HDDs", "64GB DDR4", "2x E5-2680 v4"),
so check in this order:

1. **part** — caddy/sled/tray/rail-kit/riser/fan/bracket/cage/blank/bezel/
   shroud/heatsink/baffle (accessory that mentions a server model — NOT a server
   to buy)
2. **server** — chassis model `dl380[p]?/dl360[p]?/dl380e/dl360e/dl580/
   poweredge/r\d{3}/proliant/rack server/barebone/1u/2u`
3. **nvme / ssd / hdd** (storage)
4. **ram / gpu / cpu**

Gotcha: `\bdl380\b` does NOT match "DL380p" (the "p" suffix) — use `dl380[p]?`.
HP Gen8 = "p"/"e" suffix (DL380p/DL380e); Gen9/Gen10 = plain "DL380".

## Server generation mapping (for ranking "best Gen8/9/10 to buy")
- HP Gen8 = DDR3, E5-2600 v2 — "gen8"/"g8"/"dl380p"/"dl360p"/"dl380e"/"dl360e"
- HP Gen9 = DDR4, E5-2600 v3/v4 — "gen9"/"g9"
- HP Gen10 = DDR4, Xeon Scalable — "gen10"/"g10"
- Dell equivalents: R720/R620 = gen8-era (DDR3); R730/R630 = gen9-era (DDR4);
  R740/R640 = gen10-era (DDR4 scalable).

RAM does NOT cross generations (DDR3 vs DDR4) — the "buy a server to strip for
RAM to upgrade another" play only works WITHIN a generation. HDD/SSD/NVMe/NIC/
PSU/RAID cards strip cleanly ACROSS generations.

## Storage / dedup
`marketplace_listings` has NO unique constraint on `url` or `source_id` (only
pkey on `id`), so dedup is manual: load
`SELECT source_id FROM marketplace_listings WHERE source='picclick'` into a set,
skip any listing whose item id is already present before inserting.
