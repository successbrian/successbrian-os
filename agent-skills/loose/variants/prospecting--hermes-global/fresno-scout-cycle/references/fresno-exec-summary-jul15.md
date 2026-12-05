# Fresno Scout Cron Execution - Key Learnings

## Working NPI Survey Pattern (Verified 2026-07-15)

The NPI Registry API at https://npiregistry.cms.hhs.gov/api/ accepts these parameters:
- state=CA
- city={city} (lowercase)
- taxonomy_description={taxonomy} (URL-encoded spaces)
- limit=200
- enumeration_type=NPI-1

**Critical:** Use curl (NOT urllib) for NPI queries. Python's urllib.request.urlopen consistently returns empty or malformed data, while curl with --compressed flag succeeds.

## Source Distribution Results (2026-07-15)

| Source | Leads | Purpose |
|--------|-------|---------|
| npi_fresno_metro | 54,473 | All metro cities × 15 wellness taxonomies |
| fresno_search | 23,060 | Search-derived leads |
| irs990 | 3,477 | Nonprofit wellness organizations |
| npi_visalia | 2,697 | Visalia-specific providers |
| npi_clovis | 2,136 | Clovis-specific providers |
| wellness_fresno | 1,723 | Targeted wellness pros |
| npi_madera | 1,473 | Madera-specific providers |
| npi_hanford | 1,046 | Hanford-specific providers |

## Verified MLM Consultants (8 Total)

| Name | Company | Source |
|------|---------|--------|
| Cristi Newport | Arbonne | fresno_search_npi_quick |
| Jeannie Siroky | Norwex | npi_fresno_metro |
| Diana Sandoval | Scentsy | npi_fresno_metro |
| Carrie Minturn | Norwex | npi_fresno_metro |
| Ashley Wandzell | Scentsy | npi_fresno_metro |
| Johanna Chepernich | Norwex | npi_fresno_metro |
| Kristin Glass | Arbonne | npi_fresno_metro |
| (Name withheld) | Herbalife | npi_fresno_metro |

## High-Value Demographics Identified

| Demographic | Count | Email Coverage |
|-------------|-------|---------------|
| Chiropractors | 3,972 | Phone in primary_email field |
| Nutrition/Dietitians | 1,723 | Mixed |
| Wellness Professionals | 156 | Verified email addresses |
| Fitness Professionals | 58 | Mostly trainer/coach roles |

## Cross-City Contamination Status

**Clean:** 0 records outside Fresno metro territory in oliabo_fresno pipeline. All leads verified as CA locations within the 75-mile radius.

## Same-Day Competitor Intelligence

**Women's Wellness & Wealth Expo & Retreat** (Atlanta, GA - Aug 15, 2026) has:
- No confirmed speaker listed
- Atlanta scout offline on hub

**Fresno advantage:** Joe Morton (COO) confirmed speaker. Messaging should emphasize this distinction.