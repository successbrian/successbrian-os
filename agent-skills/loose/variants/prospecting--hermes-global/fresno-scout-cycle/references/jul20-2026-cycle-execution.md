# Fresno Scout Cycle - Jul 20, 2026 Execution Report

## metrics.jsonb
```json
{
  "pipeline_total": 137504,
  "ca_leads": 137043,
  "out_of_state": 428,
  "high_score_70_plus": 144,
  "wellness_expanded": 1784,
  "chiropractors": 2557,
  "mlm_consultants_ca": 8,
  "ecosystem_metro_total": 24125,
  "ecosystem_metro_phone": 549,
  "ecosystem_metro_email": 2,
  "npi_today_new": 544,
  "npi_with_fresno_area_code": 483
}
```

## NPI Phone Extraction Fix (CRITICAL)
The NPI API uses DIFFERENT field names than documented elsewhere:
- **Wrong:** `address_type == 'LOCATION'`, `telephone`
- **Correct:** `address_purpose == 'LOCATION'`, `telephone_number`

This is the second time this bug surfaced (previously documented in references/npi-telephone-field-fix.md). The script now correctly extracts phones.

## Sources With Phones (Fresno Metro)
| Source | Total | With Phone |
|--------|-------|------------|
| npi_fresno_metro | 24,125 | 544 |
| atlanta_search | 29 | 3 |
| npi_chicago | 1 | 1 |

**All other sources have 0 phones.**

## Email Quality Warning
The 2 emails in ecosystem_central Fresno metro are institutional NPI provider emails:
- `info@naturalpathfresno.com` (from directory, not NPI)
- Most NPI leads have email = '' (NPI API does not return emails)

## High-Score Prospects (Score ≥ 70)
**144 leads** across Fresno metro with high lead scores. All are dietitians/nutritionists - no personal emails, phones needed.

| Sample | Occupation | City | Score |
|--------|------------|------|-------|
| Jill Clayton | Registered Dietitian | Fresno | 80 |
| Karen Cohen | RD - Dietitian | Fresno | 80 |
| Rebecca Domrese | R.D. - Dietitian | Visalia | 80 |

## Cross-City Status (Verified Jul 20, 2026)
| Scout | Status | Aug 15 Event | Viable |
|-------|--------|--------------|--------|
| oliabo-fresno | Active | Dream Big Fresno | YES |
| oliabo-atlanta | OFFLINE | Women's Wellness & Wealth Expo (Competitor) | NO |
| oliabo-nashville | OFFLINE | No Aug 15 event | NO |
| oliabo-chicago | OFFLINE | No Aug 15 event | NO |

**Cross-promo NOT viable:** Atlanta has competitor event same day (Aug 15).