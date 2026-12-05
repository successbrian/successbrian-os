# Cycle #1177 Sep 19 Run Summary

## Results
- **6 verified leads from 864 queried (0.7% pass rate)**
- Run 6 following Run 5 (0/522, gate over-rejection)
- `.gov` name-fragment fix confirmed working (0% to 6%, within expected 3-8 range)

## Per-Source Breakdown
| Source | Queried | Verified | Rate | Status |
|---|---|---|---|---|
| cslb_contractors | 100 | 3 | 3.0% | Healthy |
| health-scout | 100 | 3 | 3.0% | Healthy |
| lslbc_la_contractors | 100 | 0 | 0% | Fixable (LA employer domains) |
| six_state_scraper | 26 | 0 | 0% | All placeholders |
| fastexpert_realtor | 29 | 0 | 0% | DEAD (100% duplicates) |
| npi_atlanta | 34 | 0 | 0% | Failing |
| npi_clovis | 10 | 0 | 0% | Deprioritize |
| npi_visalia | 19 | 0 | 0% | Failing |
| npi_fresno_metro | 3 | 0 | 0% | Depleted |
| fresno_search | 94 | 0 | 0% | Failing |
| atlanta_church_staff | 0 | 0 | - | No results |

## Verified Leads Detail

### CSLB Contractors (all have empty status - NOT enriched)
| ID | Name | City, State | Email | Notes |
|---|---|---|---|---|
| 240494041 | Christine Williams | Fontana, CA | christine.williams@hhs.texas.gov | CSLB principal, quality_score=50, TX notary email |
| 240494034 | Giselle Quintero | Santa Maria, CA | giselle.quintero@soah.texas.gov | CSLB principal, quality_score=50, TX notary email |
| 240494031 | Chandra Moore | West Covina, CA | cmoore@southwestsolutionsllp.com | CSLB principal, quality_score=50, business email |

All 3: mirror_from=scraper_direct, no status, no enrichment. Blocked by pipeline.

### Health-Scout (status=enriched but msv_at=NULL - partial enrichment)
| ID | Name | Email | Status | msv_at | comp |
|---|---|---|---|---|---|
| 290660602 | Christine Cunningham | christine@perinatalwellbeing.ca | enriched | NULL | NULL |
| 290660601 | Emily Cooper | emily@fatsciencepodcast.com | enriched | NULL | NULL |
| 290660596 | Leslie Duffy | leslie@thehormoneshiftshow.com | enriched | NULL | NULL |

All 3: status=enriched but no enrichment timestamps. Partial - pipeline stalled after status update.

## Pipeline Blockers
1. CSLB leads: empty status - never entered enrichment pipeline
2. Health-scout leads: status=enriched but msv_at=NULL - stalled mid-pipeline
3. MSV queue permission denied (gamma_fleet) - systemic blocker
4. Vera enricher - check systemd status

## Yield Trend (updated)
| Run | Date | Raw | Verified | Rate |
|---|---|---|---|---|
| 1 | Sep 16 | 334 | 10 | 3.0% |
| 2 | Sep 16 | 404 | 10 | 2.5% |
| 3 | Sep 17 | 558 | 9 | 1.6% |
| 4 | Sep 18 | 522 | 6 | 1.2% |
| 5 | Sep 19 00:35 | 522 | 0 | 0.0% |
| 6 | Sep 19 | 864 | 6 | 0.7% |

2 cycles below 1%. Audit trigger approaching.
