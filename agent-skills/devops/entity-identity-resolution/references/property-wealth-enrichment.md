# Property / Wealth Enrichment (high-ticket lead qualification)

Goal: qualify wealth for life insurance, annuities, and high-ticket offers by determining
if a lead is a homeowner with equity.

## Data source
County assessor / tax-roll records — public, free, but PER-COUNTY (no single national free
API). For national coverage buy a parcel dataset: Regrid = budget option, ATTOM/CoreLogic =
expensive full-service. Zillow/Redfin have ToS + rate-limit problems; do not build on them.

Per address, assessor records give:
- beds, baths, sq ft, year built, lot size, property type
- owner name(s)
- owner MAILING address (where the tax bill goes) — the key field

## Owner-occupancy signal (the value)
- mailing address == site address → homeowner lives there (owner-occupied)
- mailing address != site address (or PO box) → rental/investment, owner lives elsewhere

Three-way signal per lead: renter / homeowner (lives there) / absentee owner.
Home size + owner status = wealth / affordability proxy.

## Where leads are (Sep 2026)
people.people is population-proportional: CA ~33M dominates, then NY/TX/FL ~13M each,
then IL/PA/WA/VA/MA/NJ/GA/MI/MN/AZ/OH/CO/MD/NC ~4-7M. ~8M have NULL state (unaddressable),
~3M tagged "UK" (noise). Point the scraper at California counties first (Fresno/Madera/Tulare
are the recent active clusters, but LA/San Diego/Sacramento are the volume).

## Status
No property tables exist in people_unified yet (confirmed: no assessor/parcel/tax/deed
tables). This is a BUILD, not an existing capability. It depends on correct addresses first —
see the parent SKILL.md re-link, since people.addresses is currently lumped.

## FEC deep data (parallel recovery)
80K `fec_deep_enrich` tasks were queued (task_type='fec_deep_enrich', source_group='fec_reclaim',
prompt_data = name/city/state/zip + recover[employer,occupation,amount,date,committee]).
The openFEC API is public/free (needs a key) and returns employer + occupation per contribution.
No worker processes this task_type yet — a FEC scraper must be built to claim them.
