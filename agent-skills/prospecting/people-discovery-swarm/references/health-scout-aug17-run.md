# Health Scout — Aug 17 Run (Cron Session)

## Summary: 5 new leads inserted | GitHub API | core budget exhausted

### Run Context
- **Date:** Aug 17, 2026
- **Method:** GitHub API — 8 searches (4 standard + 2 new angles + page-2), 60 commit fetches (full core budget)
- **Prior state:** 684 people / 622 emails (health-scout source)

### New Leads Inserted (IDs 237705305–237705309)
| Name | Email | Repo | Angle |
|------|-------|------|-------|
| Javier Ordonez | ordonez@gmail.com | javordlab/nightscout-meal-photos | CGM-adjacent |
| Steve Suppe | steve.p.suppe@gmail.com | ssuppe/nightscout-lucid | CGM-adjacent |
| Sudheer Kalasapati | cyrusjonathan05@gmail.com | Sudheer-kalasapati/ES-cgModule | CGM |
| Sergey Norin | snorine@gmail.com | snorin239/RamseyLean | CGM/metabolic |
| Steven Trawley | steven.trawley@cairnmillar.edu.au | trawleylab/cgm-cost | glucose (CGM cost) |

### What's Working (Aug 17)
- **CGM-adjacent angle is the freshest source** — `nightscout OR tidepool OR xdrip OR openaps OR androidaps OR "diy looping"` returned the highest new-lead yield (Ordonez, Suppe, plus Niezen/Kozak who were already in DB). This angle was NOT in prior run's query bank.
- **"glucose" angle** — `"continuous glucose monitor" OR "prediabetes" OR "blood glucose"` yielded Steven Trawley (fresh) + Kin Lane (kinlane@gmail.com, already in DB from business-credit run).

### Saturation State (post-Aug-17)
| Category | Status |
|----------|--------|
| GLP-1/Drugs | SATURATED — all commit authors in DB |
| Inflammation | SATURATED |
| Metabolic page 1-2 | SATURATED (Trawley was page 2 overlap) |
| CGM page 1 | Mostly saturated — only 2 new (Kalasapati, Norin) |
| CGM-adjacent (Nightscout/Tidepool/xDrip/OpenAPS/AndroidAPS) | **FRESH — prioritize next run, try page 2** |
| glucose (CGM cost/prediabetes) | FRESH — try more variations |

### Already-in-DB (dupes filtered this run)
Gerrit Niezen (gerrit@tidepool.org), Milos Kozak (m.kozak@sysop.cz), Chris Davidson, Patrick Szalewicz, Dorsa Abrishami, Kin Lane (kinlane@gmail.com).

### Operational Notes
- Core budget (60/hr) is fully exhausted by ~60 commit fetches + 8 searches (searches count against the separate `search` 10/min resource). Plan: max ~45 commit fetches per run to leave headroom for a second pass.
- `SELECT ... WHERE first_name ILIKE ...` on people.people times out (>720s) — no index on name. **Always dedup by email only** (people.emails.email), never by name.
- `people.people.id` now HAS a proper `nextval('people.people_id_seq')` DEFAULT — the old "no default sequence" pitfall is resolved. Still use explicit `nextval()` + `currval()` in a single `psql -f` batch for the email link.
- Next angles to try: Nightscout/Tidepool page 2, `"diy looping" OR "closed loop"`, `"insulin" OR "type 1 diabetes"` (broader), `"continuous glucose monitor"` + brand terms (Dexcom, Libre, Omnipod).
