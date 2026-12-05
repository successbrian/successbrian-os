# Fresno Scout Cycle — July 19, 2026 Verified Metrics

## Pipeline Status (Verified)
| Source | Count | Notes |
|--------|-------|-------|
| msv_verified | 67,552 | Largest source (60.7%) — verified Fresno metro |
| npi_fresno_metro | 18,177 | 16.3% of pipeline |
| fresno_search | 11,530 | 10.4% of pipeline |
| fresno_search_npi_quick | 195 | Small quick survey source |
| irs990 | 3,751 | 3.4% of pipeline |
| npi_visalia | 1,809 | 1.6% of pipeline |
| wellness_fresno | 1,723 | 1.5% — core demographic |
| npi_clovis | 1,429 | 1.3% |
| thatsthem_relative | 1,052 | 0.9% |
| npi_madera | 974 | 0.9% |
| npi_hanford | 699 | 0.6% |
| fec_donor_2010 | 626 | 0.6% |
| thatsthem_split | 612 | 0.6% |
| npi_tulare | 478 | 0.4% |
| fec_donor_2014 | 110 | 0.1% |

```sql
SELECT source, COUNT(*) as cnt FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
GROUP BY source ORDER BY cnt DESC;
```

## Key Metrics
- **Total Pipeline**: 111,225 (↑18.8% from Jul 14: 93,799)
- **Email Verified**: 57,160 (↑1,182% from Jul 14: 4,452)  
- **Wellness/Health/Fitness**: 3,205
- **MLM Consultants**: 8 (Norwex 3, Arbonne 2, Scentsy 2, Herbalife 1, Dottera)
- **Contamination**: 0 (clean)

## Agent Registration Verification
```
Agent: oliabo-fresno
Host: alpha (correct)
Role: scout (correct)
Status: active
```

## Aug 15 Cross-City Conflict
Two events confirmed:
1. **Dream Big Fresno** — Fresno, CA (Joe Morton speaking)
2. **Women's Wellness & Wealth Expo & Retreat** — Atlanta, GA (no listed speaker)

**Strategic opportunity**: Atlanta scout is offline. Atlanta wellness prospects in Fresno pipeline can be cross-promoted with travel incentive, emphasizing Joe Morton (confirmed speaker) vs. Atlanta's no-speaker event.

## Fleet Status
- **Known agents**: 11
- **Active agents**: 7
- **Offline agents**: 4 (including oliabo-atlanta, oliabo-chicago)

### Active Agents
| Agent | Role | Host |
|-------|------|------|
| altair | orchestrator | k11-alpha |
| meghan-alpha | ceo-orchestrator | alpha |
| mavity-zero | communications-manager | node-zero |
| oliabo-edina | event-recruiter | k11-alpha |
| instagram-scraper | unknown | unknown |
| oliabo-drjerry-zoom | unknown | unknown |
| oliabo-fresno | scout | alpha |

### Offline Agents (Available for cross-reach)
- oliabo-atlanta (atlanta-scout) — August event conflict
- oliabo-chicago (city-scout) — Chicago blueprint available