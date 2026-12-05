# Source Rotation Priorities

## Current Yield Ranking (Cycle #1020)

| Source | Notes | Email Yield | Status |
|--------|-------|-------------|--------|
| `scout_routing` | Real estate agents, multi-state, clean emails | High | Active |
| `unified_agents|ca_dre_roster` | CA real estate agents | Good | Active probe |
| `npi_visalia` / `npi_clovis` | Nurses, front-line | Medium | Active (dry in off-cycles) |
| `npi_madera` / `npi_hanford` | Healthcare professionals (social workers, pharmacists, PTs, physicians, dentists, psychologists, chiropractors, dietitians) | Medium | Active probe |
| `six_state_scraper` | Mixed church/wellness, MN/IA/WI | Medium | Active |
| `cslb_contractors` | CA licensed contractors | 100% | Active |
| `lslbc_la_contractors` | LA/TX contractors | 100% | Active |
| `dc_notary_dir` | DC notaries | Low | Active |
| `npi_fresno_metro` | CA nurses | Low | Active |

## Retired Sources (Do Not Query)
- `fastexpert_realtor` — exhausted, 0 fresh leads
- `church_staff_atlanta` — exhausted, 0 fresh leads
- `npi_nashville_Nurse_Practitioner` — exhausted, 0 fresh leads

## Probes
Run source yield probes before each cycle to detect exhaustion:
```sql
SELECT source, COUNT(*) as total,
       COUNT(primary_email) as with_email
FROM people.people
WHERE source IN (<active_sources>)
GROUP BY source
ORDER BY total DESC;
```

Flag any source with runway < 5 cycles for SOURCES_CONFIG review.
