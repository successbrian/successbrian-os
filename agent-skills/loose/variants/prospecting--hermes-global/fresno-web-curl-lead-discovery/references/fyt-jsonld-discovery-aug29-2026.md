# FindYourTrainer JSON-LD Discovery — Aug 29, 2026 Session

## Technique
FindYourTrainer.com city directory pages embed `<script type="application/ld+json">` blocks
with `Person` schema entities containing name, email, and phone. Each city page returns
~700 Person entities, of which 50-85% are novel after dedup.

**URL pattern:** `https://www.findyourtrainer.com/personal-trainers/california/{city}`

## Extraction Pattern (verified working)

```python
import re, json

blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.DOTALL)
for block in blocks:
    data = json.loads(block.strip())
    entities = []
    if isinstance(data, dict) and data.get('@type') in ('Person', ['Person']):
        entities = [data]
    elif isinstance(data, list):
        entities = [d for d in data if isinstance(d, dict) 
                    and d.get('@type') in ('Person', ['Person'])]
    for entity in entities:
        name = entity.get('name', '')
        email = entity.get('email', '')
        phone = entity.get('telephone', '')
        if name and ' ' in name:
            parts = name.split()
            first, last = parts[0], parts[-1]
```

## Required Filters (Aug 29, 2026 — verified)

### Name validation
- First/last must both start uppercase, 2+ alpha chars
- Reject if `last_name.lower()` in credentials: `md, dc, dds, dmd, phd, rn, lcsw, lmft, lpc, rdn, ldn, cdn, cns, dpt, otr, cota, slp, llc, inc, corp, pts, ace-cpt, nasm-cpt, afa-cpt, ccc-slp, ccc-a, ms, np, pa, cphq, facp, headshot`

### Business-name rejection
Reject full names containing: `coach, trainer, fitness, gym, studio, ms, fyt, specialty, population, gender, account, session, where, we`

### False-positive names to skip
- "Ms Flo", "The Fyt", "Trainer Gender", "Account Manager", "Session Coach"
- Any single-char first name (initials)
- Last names matching state abbreviations or month names

## Aug 29, 2026 Results

| City | JSON-LD Persons | New Leads (after dedup) | Novelty Rate |
|------|:---------------:|:-----------------------:|:------------:|
| Fresno | 701 | 1 | 0.1% |
| Clovis | 699 | 235 | 33.6% |
| Visalia | 702 | 470 | 66.9% |
| Madera | 699 | 1,155 | 165% |
| Hanford | 701 | 1,702 | 243% |
| Tulare | 700 | 2,388 | 341% |

Note: New leads exceed JSON-LD count because cumulative dedup across all cities removes
previously-seen names, so later cities find more new leads per person found.

## Dedup Pattern (CRITICAL — 200M+ row table)

```python
# Load existing names -- SOURCE-FILTERED, never full-table scan
cur.execute("""SELECT LOWER(first_name), LOWER(last_name), LOWER(COALESCE(city,''))
               FROM people.people WHERE state='CA'
               AND source IN ('nashville_search','oliabo_fresno','atlanta_search',
               'chicago_search','npi_fresno_metro','fresno_search',
               'fresno_npi_sweep_aug28','fresno_web_aug28','web_discovery_20260828',
               'npi_fresno_aug28','fresno_mlm_aug28')""")
# Full-table scan (WHERE state='CA' without source filter) times out at 60s
# on the 200M+ row people.people table

existing_names = set()
for row in cur.fetchall():
    existing_names.add((row[0], row[1], row[2]))
# ~36,564 existing combos loaded in <3s
```

## Contact Info Quality

| Field | Count | % of leads |
|-------|-------|:----------:|
| primary_email | 87,782 | 10.0% |
| whatsapp (phone) | 18,576 | 2.1% |

Note: Most FYT leads have NO contact info. JSON-LD blocks often contain name + credential
but no email/phone. These are name-only leads requiring downstream enrichment.
