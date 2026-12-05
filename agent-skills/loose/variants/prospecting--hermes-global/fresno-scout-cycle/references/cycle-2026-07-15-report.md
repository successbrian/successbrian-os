# Fresno Scout Cycle Report — July 15, 2026

**Timestamp:** Jul 15, 2026 cycle run

## Pipeline Summary (Verified Jul 15)
| Metric | Value | Delta |
|--------|-------|-------|
| Total leads | **37,727** | Stable from Jul 14 |
| Emails attached | **0** | ⛔ Critical bottleneck |
| Email coverage | **0.0%** | Plateaued at zero |
| Null scores | **1,166** | ±0 |

## Source Inventory (Top 10)
| Source | Count | Notes |
|--------|-------|-------|
| npi_fresno | 11,165 | Healthcare providers (phone-only) |
| fresno_search | 6,441 | Wellness-adjacent professionals |
| chicago_search | 5,089 | ⚠️ Cross-city contamination |
| irs990 | 3,477 | IRS nonprofit filers |
| npi_visalia | 2,961 | Healthcare providers |
| npi_clovis | 2,238 | Healthcare providers |
| npi_madera | 1,583 | Healthcare providers |
| npi_hanford | 1,178 | Healthcare providers |
| npi_tulare | 824 | Healthcare providers |
| fresno_searxng | 8 | MLM contacts (degraded) |

## NPI Metro Sources Detected
- npi_visalia: 1,842
- npi_fresno: 1,668
- npi_clovis: 1,444
- npi_madera: 950
- npi_hanford: 704
- npi_tulare: 416

Total NPI-derived: 13,468 (54% of pipeline)

## Event Intelligence

### Dream Big Fresno (Aug 15, 2026)
- Speaker: Joe Morton (COO) ✅
- Status: Active in DB
- has_evoo: true, has_flex: true

### Same-Day Competitor (CRITICAL)
**Women's Wellness & Wealth Expo & Retreat**
- Date: 2026-08-15 (identical to Dream Big Fresno)
- Venue: Courtyard by Marriott Atlanta Northlake
- Wellness/wealth intersection with Evoo/FLEX presence

### Other Atlanta Events (12 active)
- Jul 15-16: Healthcare & Business Networking mixers
- Jul 17: The Reset with Dr. Sherry ($118 luxury wellness)
- Jul 23: Black in Wellness ATL Meet-Up
- Jul 25: Atlanta Ice Cream & Wellness Festival
- Aug 5: Healthcare Networking Ladybird Grove
- Aug 29: Longevity, Wellness & Biohacking Expo
- Sep 12: Black Men Wellness Day
- Sep 16: Health Connect South (Georgia Aquarium)
- Oct 31: Healthy Living Expo (Perimeter Mall)

## Delivery Status
- A2A message to altair: ✅ Successful (message queued)
- DB agent report: ✅ Successful (PGPASSWORD env var pattern works)
- Hub poll/heartbeat: ⚠️ Endpoint method not found (agent not registered)

## Notes
1. **0% email coverage** is the critical bottleneck — pipeline has grown to 37,727 without email enrichment
2. SearXNG fully degraded for Fresno MLM queries (only 8 leads via fresno_searxng)
3. Cross-city source contamination persists (chicago_search: 5,089 leads in Fresno pipeline)
4. Same-day competitor: Women's Wellness & Wealth Expo in Atlanta (Aug 15) — no speaker listed, Fresno has Joe Morton advantage
5. Atlanta event calendar fully mapped: 12 active events, Aug 5 is next Atlanta wellness event before the conflict