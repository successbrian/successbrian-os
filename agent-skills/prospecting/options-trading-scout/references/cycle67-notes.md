# Cycle 67 (Aug 22, 2026) — Reserve drain (zero clone cost)

**Result: 30 net-new** (DB 1340 → 1370, emails 1316 → 1346).

Drained `/tmp/cycle66_netnew_reserves.json` (31 clean) using a first/last/email-format
drainer (`/tmp/drain_cycle67.py` — psycopg2 `= ANY(%s)` email dedup against full
`people.emails`). 30 inserted, 1 skipped (Davis Edwards — famous-quant name dup flagged
in cycle66 notes).

## Inserted (30)
Nicolò Crucco, Sigurd Rømer, Shiwen Xia, Benjamin Stemper, Yingxin Lin, Brian Ding,
Xicheng Jiang, Renee Reynolds, Upamanyu Pathare, Silvi Pandey, Harsh Mishra, Rohit Verma,
Luqman Shamsuddin, Aldifahmi Sihotang, Partha Kuila, Andrew Madigan, Mariusz Kotas,
Chris Chow, Zsolt Kormany, Larry Richards, Nikola Krivacevic, Carlo Lepelaars,
Ludovic Coquelle, Pavin Joseph, Mike Willett, James Ma, Tiago Moreira, Aldo Dector,
Piero Paialunga, Muru Raj.

## Notes
- cycle66 reserves had `first`/`last`/`email` keys (NOT the `name`/`repo`/`stars` shape
  expected by `scripts/drain_netnew_reserves.py`). Wrote a one-off drainer for this shape.
- NFKD normalization decomposes accents (Nicolò → "Nicolo" + combining grave). Harmless,
  but note the first_name now carries a combining char.
- `info@carlolepelaars.nl` inserted as-is — it's a personal domain (name in the domain),
  so `info@` is the person themselves, not a role alias. Borderline; kept.
- Reserve file now EMPTY (fully drained). Next cycle: fresh GitHub search —
  `exotic option pricing` p3+, `local volatility` p2+, `swaption` p2+, `rough volatility` p2,
  `hull white` p3, `vasicek` p3. Keep cycle66 garbage filters (machine-hostname emails,
  no-@ fields, domain-token surnames callme/capital/agent/mordor/sigvol).
