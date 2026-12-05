# Cron-Mode Web Discovery for Fresno — Aug 23, 2026 Session Findings

## Environment
- **Host**: Linux 6.8.0-137-generic, cron mode, no user present
- **Profile**: oliabo-atlanta
- **DB**: people_unified (Unix socket, user=successbrian) + ecosystem_central (TCP 127.0.0.1, user=memory_writer)
- **Event**: Dream Big Fresno — Aug 15, 2026

## NPI Saturation (Confirmed)
- **Taxonomies tested**: massage_therapist, orthotist × Fresno/Clovis/Visalia
- **Results**: 221 NPI providers fetched, 211 already exist, 10 new = **95.5% dup rate**
- **Action**: Pivot to web_search TOOL + orphan reconciliation

## web_search TOOL Results (14 queries)

### Working Queries:
| Query | Business URLs Found |
|---|---|
| `"Fresno" "dentist DDS" "Dr" site:.com -wikipedia -tripadvisor` | mirelezdental.com, fresnodentistdds.com, smilesbydrdonan.com, dentistsup.com |
| `"Fresno" "chiropractor" "clinic" site:.com` | hokokianchiropractic.com, painandinjurychiropractic.com, yellowpages.com |
| `"Fresno" "massage therapy" "spa" site:.com` | Metropolis Body Spa, alumnius.net |
| `"Clovis California" "wellness" "coach" site:.com` | LinkedIn: Anita Armstrong |

### Noisy/Failed Queries (60-70% Wikipedia/tourism noise):
- `"Fresno California" "health coach" website about`
- `"Fresno" "Arbonne" OR "doTERRA" OR "Norwex" site:.com`
- Broad queries with multiple OR terms

## Page Crawl Results (8 URLs)
| URL | Email Found |
|---|---|
| mirelezdental.com | None (contact form) |
| fresnodentistdds.com | None (contact form) |
| dentistsup.com/fresno-ca | None |
| hokokianchiropractic.com | None |
| painandinjurychiropractic.com | None |
| linkedin.com profiles | None (JS-rendered) |

**Email yield: 0/8 pages.** All Fresno business pages use JS contact forms. Name-only leads need enrichment.

## Garbage Records Removed (9)
Business names and nav text incorrectly parsed as person names: "Unique Orthodontics", "Seeing Believing", "Our Team", "Meet Orthodontics", "Our Vision", "Our Philosophy", "John D.M.D.", "Dr. Tatum", "Dr. Shamlian".

## Orphan Reconciliation Results
- **Before**: 766 orphaned Fresno metro leads (742 nashville_search, 24 atlanta_search)
- **Linked**: 766 via batch INSERT INTO people.pipelines
- **After**: 0 orphans remaining

## Pipeline Totals (Post-Cycle)
| Metric | Count |
|---|---|
| oliabo_atlanta CA total | 739,120 |
| Fresno metro linked | 738,135 |
| atlanta_search Fresno metro | 28,107 |

## Sources Blocked in Cron Mode (Aug 23)
| Source | Block |
|---|---|
| SearXNG (100.118.196.66:8888) | Raw IP blocked |
| Google (curl) | Captcha / 429 |
| Bing RSS | Non-local results |
| MLM locators | 403/404/JS |
| Legacy.com | 403 on individual pages |
| Chamber dirs | JS-rendered |
| Craigslist | Cloudflare |
| Church dirs | JS-rendered in Fresno |

## Key Takeaway
When NPI is saturated and search engines are blocked in cron mode:
1. **web_search TOOL snippets** contain real person names — no page crawl needed
2. **Orphan reconciliation** links 100x more records than new discovery
3. **Email extraction fails** on all Fresno business pages — enrichment pipeline is critical