# Socrata Portal-Specific Discovery (Sep 16 2026)

## Critical: Global Catalog API Does Not Return Domain Field

The global Socrata catalog API (`https://api.us.socrata.com/api/catalog/v1?q=<term>&limit=N`)
returns dataset metadata **without** a `domain` field in each `resource` object.

Verified: `domain=MISSING` for ALL results across 40+ search terms (contractor, notary,
cosmetology, barber, real estate, etc.).

Both endpoints lack domain:
- Global catalog: `?q=<term>` → results have `name`, `id`, `description` but NO `domain`
- IDs API: `?ids=<id>` → also returns `domain=MISSING`

**WORKAROUND: Portal-specific search.** Search each portal individually:
```
https://data.<portal>.gov/api/catalog/v1?q=<term>&limit=10
```
This returns results WITH a known domain (it's implicit from the portal URL).

## Portal Search Pattern

```python
# Each portal search returns datasets with implicit domain
for portal, terms in [("data.wa.gov", ["contractor", "barber", "cosmetology"]),
                       ("data.mo.gov", ["contractor", "license", "registry"])]:
    for term in terms:
        url = f"https://{portal}/api/catalog/v1?q={term}&limit=10"
```

## Portal Results (Sep 16 2026)
Portals returning results for person-name+email datasets:
- `data.wa.gov` - contractor, barber, cosmetology (10 results each)
- `data.mo.gov` - contractor, license, registry (10 results each)

Portals with 0 results for tested terms: co, or, idaho, utah, az, nv, nm, ar, ks, ne, sd, nd, wi, il, mich, in, oh, pa, ny, md, va, nc, sc, ga, fl, tn, al, ms, la, wv, vermont, maine, nh, ct, ca, colorado, northcarolina, georgia, delaware.

## Known Exhausted Portals
- data.nj.gov - TX Notary, NJ certified-byzip drained
- data.texas.gov - multiple datasets drained
- data.nola.gov - STR datasets drained
- data.sfgov.org - CSLB already ingested
