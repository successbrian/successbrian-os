# Aug 31 2026 — Deep-Cut Podcast Rotation + Socrata Discovery Probe

## Headline: deep-cut niche rotation STILL restores podcast yield

The ~380-term pool is NOT fully exhausted. Two fresh "deep-cut" batches of
solo-maker/hobby niches — the kind you'd never guess are podcasts — yielded
**85 net-new leads** (37 + 48), against a baseline where the prior "untried"
batch (`fresh_0901b.py`, 32 terms) returned **0**.

| Batch | Terms | New inserts |
|-------|-------|-------------|
| `fresh_0901b.py` (32 "untried" terms) | crochet, embroidery, soap making, sourdough, bass fishing, bookkeeper, florist, drone pilot, … | **0** (135 unique emails, all dupes) |
| `fresh_0901c.py` (24 deep-cut) | whittling, woodturning, spinning yarn, needlepoint, basket weaving, rug hooking, model trains, rc airplanes, coin collecting, watchmaking, clock repair, piano tuning, luthier, knife making, gunsmith, farrier, fermentation, home canning, charcuterie, distilling, land surveying, process server, private investigator, home staging | **37** |
| `fresh_0901d.py` (24 deep-cut) | bookbinding, letterpress, screen printing, sign painting, glass fusing, lampworking, lapidary, rock polishing, pyrography, spoon carving, felting, bobbin lace, tapestry weaving, miniature painting, saddle making, boot making, millinery, shoe repair, book restoration, hand lettering, chainsaw milling, equine dentistry, sheep farming, pigeon racing | **48** |

### Why `fresh_0901b.py` returned 0 despite the docstring

The script header claimed "32 genuinely untried niches (verified unused vs 339
prior-run terms)". It was **stale** — those terms had already been harvested in a
prior session, so 135 unique emails all deduped to 0 inserts. **Lesson: never trust
a prior script's docstring claim of "untried".** Re-run the used-term scanner
(`grep "… podcast"` across `general_scout*.py`) against the *live* pool before
running — see `general-scout-podcast-rss-method` → "Used-Term Detection Pattern".

### The deep-cut formula

Genres that keep working: obscure hand-craft hobbies (spinning, felting, bobbin
lace, rug hooking, lapidary, pyrography), niche repair/restoration trades
(watchmaking, clock repair, piano tuning, shoe repair, book restoration, millinery),
and specialty animal trades (farrier, equine dentistry, pigeon racing). Solo-practitioner
podcasts host their own RSS with `<itunes:owner>` personal email.

## Socrata discovery probe — catalog behavior + no-email dead-ends

### Global catalog endpoints (Aug 31)
- `https://api.us.socrata.com/api/catalog/v1?q=<keyword>&max=30` → **returns 0 results**
  (still broken — was already noted Aug 29; confirmed again Aug 31).
- `https://api.us.socrata.com/api/catalog/v1?ids=<id>` → **WORKS** — use it to resolve a
  dataset's true portal domain. Response: `results[0].metadata.domain` (NOT top-level
  `domain`, which is empty/misleading).

### Portal-specific `api/catalog/v1?q=` returns the GLOBAL list
`https://data.<portal>.gov/api/catalog/v1?q=<kw>&limit=20` does NOT scope to that
portal — it returns the same cross-portal global set regardless of which portal you
hit. To get the *true* domain for a candidate ID, use the `?ids=` endpoint above.

### New no-email dead-ends confirmed (do NOT re-try)
Probed columns via `<domain>/api/views/<id>.json` — all have NO email field
(only `mailing_address`/`mailingzip`, which are postal, not email):

| Dataset | Domain | ID | Name fields present | Email? |
|---------|--------|----|--------------------|--------|
| Active Notaries | data.oregon.gov | j2pk-zk6z | first_name, last_name | ❌ |
| Appearance Enhancement / Barber Individual | data.ny.gov | ucu3-8265 | license_holder_name | ❌ |
| Mold Individual Licenses | data.ny.gov | h6jr-vxqt | first_name, last_name | ❌ |
| Building Codes Contractor/Individual | data.oregon.gov | vhbr-cuaq | full_name | ❌ |
| Elevator Individual Licenses | data.ny.gov | cxfs-ya8e | first_name, last_name | ❌ |
| Individual Navigators | data.mo.gov | w5xs-s3mj | last_name, first_name | ❌ |
| TxRC Individual Licensees | data.texas.gov | yqzs-yaft | last_name, first_name | ❌ |
| CPA All Status | data.colorado.gov | jzq6-fyp7 | lastname, firstname | ❌ (only `mailzipcode`) |
| PA Professional Licensee | data.pa.gov | fwj2-whnj | boardname, professionname | ❌ |
| Horse Racing Licensing | data.ny.gov | cz9u-yj7m | name | ❌ |
| Norfolk SWaM Certified Businesses | data.norfolk.gov | 393b-ph9i | company_name, business_name | ❌ |
| CDB Registered Vendors | illinois-edp.data.socrata.com | 3dh9-yktq | vendor_name | ❌ |
| SBS Certified Business List | data.cityofnewyork.us | ci93-uc8s | first_name, last_name | ❌ (only mailing*) |
| Minority Business Enterprise (MD) | opendata.maryland.gov | djj3-7sjc | — | ❌ |

**Takeaway:** the email-bearing Socrata well is genuinely near-dry. Person-name +
email datasets (TX Notary, DE wastewater, NJ SAVI, NOLA STR/DBE, Montgomery
vendoremail) are all drained. Licensing-board is now a low-yield tail, not a primary
engine. Keep podcast deep-cut rotation as the near-term producer.

## TX Notary tail (Aug 31)
`general_scout_licensing_str_scrape_0826_fixed.py` re-run: 462,832 unique valid
emails fetched (TX Notary now at 600K row_limit), **41 net-new inserts**. TX Notary
is ~84% drained (481K already in `oliabo_leads` of ~571K total). The combined
vendor script (`general_scout_licensing_combined.py`) re-run: 35,851 raw → **0 new**
(fully drained).

## Session totals (Aug 31 ~04:25–04:38)
| source | new inserts |
|--------|-------------|
| general-scout:licensing-board (0826 base FIXED) | 41 |
| general-scout:podcast-rss (batches C + D) | 85 |
| **TOTAL** | **126** |

Leak audits on the 30-min window: 0 business-name leaks, 0 bad-host leaks.
