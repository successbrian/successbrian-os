# Variant Monitoring & Nashville Pipeline Update - July 20, 2026

## Variant Monitoring Findings
When running `rpc.discover` and `agents/list`, detected the following variants:

| Variant | Status | Host | Role | Risk |
|---------|--------|------|------|------|
| `oliao-fresno` | offline | oliabo-fresno | claimed-variant | None - offline, already redirected |
| `oliao-atlanta` | None (unregistered) | None | None | Intermittent - was registered in prior cycles |

### Key Pattern
The variant `oliao-fresno` was already claimed in a prior cycle and shows `status=offline`. No hijacking risk currently. However, the Atlanta variant `oliao-atlanta` returned `status=None` suggesting it may have been purged or never properly registered.

## Nashville Pipeline Correction (Jul 20, 2026)

### Previous State (erroneous)
The skill table showed `oliabo-nashville` pipeline leads as 0.

### Verified State
```sql
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_nashville';
-- Result: 1879 leads
```

### Contamination Analysis
All 1879 leads are CA-contaminated (misrouted Fresno data):
```sql
SELECT p.state, COUNT(*) 
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_nashville'
GROUP BY p.state;
-- Result: All CA (1879)
```

This is a **cross-scout contamination** issue where Nashville pipeline contains CA leads. The contamination source is likely the `fresno_auto_route` entry method.

### Cross-Promo Viability Remains NOT VIABLE
Despite 1879 leads in Nashville pipeline:
- No Aug 15, 2026 event in Nashville/TN
- Last event: Oliabo Brentwood TN (June 26, 2026)
- Scout status: Offline
- GA contamination in Fresno pipeline: 0 wellness/MLM leads (only Registered Nurse)

## Email Count Correction
Previous metric: 77,065
Verified metric: 77,066 (via query on Jul 20, 2026)

## Hub Status (Jul 20, 2026)
```
uptime: 443788 seconds
agents: total=17, active=8, stale=1, offline=8
messages: acknowledged=865, pending=9
```