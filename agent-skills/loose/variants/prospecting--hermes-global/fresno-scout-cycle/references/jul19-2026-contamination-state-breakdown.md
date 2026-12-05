## Out-of-State Contamination Breakdown — Verified July 19, 2026

### Fresno Pipeline Contamination (oliabo_fresno)

**Total out-of-state records:** 428

| State | Count | Notes |
|-------|-------|-------|
| TX | 179 | Largest contamination source |
| NM | 167 | Second largest |
| TN | 25 | Cross-promo candidate state (but no wellness/MLM leads here) |
| FL | 15 | Minor contamination |
| OH | 13 | Minor contamination |
| CO | 12 | Minor contamination |
| IL | 7 | Minor contamination |
| SD | 6 | Minor contamination |
| PA | 3 | Minor contamination |
| GA | 1 | Cross-promo state - **0 wellness/MLM leads** (threshold NOT met) |

### GA Cross-Promo Threshold — July 19, 2026 Status

- **GA wellness/MLM leads in Fresno pipeline:** 0
- **Threshold requirement:** ≥10 wellness/MLM leads in target state with ≥50% email coverage
- **Viability:** NOT VIABLE — No cross-promo opportunity with Georgia market

### Nashville Scout Status — July 19, 2026 Snapshot

| Field | Value |
|-------|-------|
| Hub Status | offline |
| Host | k11-alpha |
| Role | city-scout |
| Pipeline Leads | 735 |
| All Location | CA (misrouted Fresno data) |
| Wellness/MLM Count | 20 (CA-only, not TN/GA) |
| Prospect Count | 0 |
| Aug 15 Event | NONE registered |

### Query Used
```sql
SELECT p.state, COUNT(*) 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
AND p.state IS NOT NULL 
AND UPPER(p.state) NOT IN ('CA') 
GROUP BY p.state 
ORDER BY COUNT(*) DESC;
```

### Action Items
- Contamination cleanup recommended (TX/NM/TN records are likely from shared sources like msv_verified)
- No GA cross-promo action required
- Nashville pipeline appears to be legacy CA data misrouted — no TN leads exist