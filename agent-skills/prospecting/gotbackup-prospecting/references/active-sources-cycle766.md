# Currently Active Sources for Got Backup Prospecting (Cycle #766)

Based on heartbeat cycle #766 verification (2026-08-29), these sources consistently yield fresh leads with valid emails:

## Verified Active Sources (Cycle #766)

### Nurses (Primary)
| Source | Fresh Rows | Valid Email % | Markets | Notes |
|--------|------------|---------------|---------|-------|
| `fresno_search` | 476 | ~11% | CA (Fresno/Hanford/Visalia) | **PRIMARY nurse reserve**, Title Case names |
| `npi_nashville_Physician Assistant, Medical` | 99 | ~1% | TN (Columbia, Hendersonville, Nashville, Toledo) | Clean TN source, NPs/LPNs |
| `npi_fresno_metro` | 19 | ~9% | CA (Fresno) | Thinning, ALL-CAPS names |

### Small Biz Owners / Contractors (Deepest Pools)
| Source | Fresh Rows | Valid Email % | Markets | Notes |
|--------|------------|---------------|---------|-------|
| `cslb_contractors` | 21,992 | 100% | CA statewide | `occupation` NULL — infer from source |
| `lslbc_la_contractors` | 3,788 | 100% | LA/TX (Metairie, Houston, Baton Rouge, New Orleans) | **VIRGIN source cycle #766**, `occupation` NULL |

### Pastors / Ministry (Secondary)
| Source | Fresh Rows | Valid Email % | Markets | Notes |
|--------|------------|---------------|---------|-------|
| `atlanta_search` | ~10+ | ~7% | GA (Atlanta, Decatur) | Below deployed window, pastoral keywords filter |

### Real Estate Agents
| Source | Fresh Rows | Valid Email % | Markets | Notes |
|--------|------------|---------------|---------|-------|
| `fastexpert_realtor` | 149 | ~23% | TN/IL (Murfreesboro, Franklin, Antioch, Chicago) | Healthy reserve, mixed-case cities |

## Exhausted / Non-Viable Sources
| Source | Status | Reason |
|--------|--------|--------|
| `atlanta_church_staff` | EXHAUSTED | 0 fresh pastoral rows with valid email |
| `plsas_staff_directory` | EXHAUSTED | All 6 teachers deployed |
| `chicago_search` educators | THINNING | 0 fresh recent cycles |
| `web-search` teachers | LIMITED | 2 fresh (yoga instructors) |
| `nashville_search` nurses | CONTAMINATED | >270M IDs have garbage placeholder names |
| `npi_nashville_Physician assistant` | BROKEN | 0 non-null occupations |
| `npi_atlanta` nurses | EXHAUSTED | All 3 valid-email deployed |
| `npi_chicago` nurses | EXHAUSTED | All 3 valid-email deployed |

## Source Activity Check Query
```sql
SELECT source, COUNT(*) as total,
  COUNT(CASE WHEN primary_email LIKE '%@%' THEN 1 END) as valid_emails
FROM people.people
WHERE source IN (
  'fresno_search', 'npi_nashville_Physician Assistant, Medical', 'npi_fresno_metro',
  'cslb_contractors', 'lslbc_la_contractors', 'atlanta_search', 'fastexpert_realtor',
  'atlanta_church_staff', 'plsas_staff_directory', 'chicago_search', 'web-search',
  'nashville_search', 'npi_nashville_Physician assistant', 'npi_atlanta', 'npi_chicago'
)
GROUP BY source ORDER BY valid_emails DESC;
```

## Key Filters for Each Source
- **fresno_search**: `AND occupation ILIKE '%nurse%' AND primary_email LIKE '%@%'`
- **npi_nashville_Physician Assistant, Medical**: `AND occupation ILIKE '%nurse%' AND primary_email LIKE '%@%'`
- **npi_fresno_metro**: `AND occupation ILIKE '%nurse%' AND primary_email LIKE '%@%'`
- **cslb_contractors**: `AND primary_email LIKE '%@%'` (no occupation filter — all NULL)
- **lslbc_la_contractors**: `AND primary_email LIKE '%@%'` (no occupation filter — all NULL)
- **atlanta_search**: `AND (occupation ILIKE '%pastor%' OR '%minister%' OR '%reverend%' OR '%rector%' OR '%worship%' OR '%pastoral%') AND primary_email LIKE '%@%'`
- **fastexpert_realtor**: `AND primary_email LIKE '%@%'` (no occupation filter)