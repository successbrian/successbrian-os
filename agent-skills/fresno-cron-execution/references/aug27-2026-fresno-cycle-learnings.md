# Key Learnings from Aug 27, 2026 Fresno Scout Cycle

## Cross-City Pipeline Contamination Scale
As of Aug 27, 2026, all cross-city scout pipelines contain hundreds of thousands of California leads each:
- oliabo_chicago: 743,526 CA leads (0 IL)
- oliabo_nashville: 837,545 CA leads (0 TN)  
- oliabo_atlanta: 832,103 CA leads (19 GA)

**Key Insight**: Pipeline name indicates which scout performed the discovery, NOT the target state. When oliabo-atlanta runs Fresno metro discovery, it inserts leads into oliabo_atlanta pipeline with city='Fresno', state='CA'.

## Direct Pipelines Query Pattern (Verified Aug 27, 2026)
For state breakdowns, query people.pipelines directly (has state/city columns) instead of joining with people.people:
```sql
-- ✅ FAST (<1s) — pipelines table has state/city columns
SELECT state, COUNT(*) 
FROM people.pipelines 
WHERE pipeline = 'oliabo_chicago' 
GROUP BY state 
ORDER BY COUNT(*) DESC;

-- ❌ AVOID — JOIN with 200M+ row people.people times out at 74s+
SELECT p.state, COUNT(*) 
FROM people.pipelines pl
JOIN people.people p ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_chicago'
GROUP BY p.state
ORDER BY COUNT(*) DESC;
```

## Scout Status Updates (Aug 27, 2026)
- oliabo-atlanta: REGISTERED, ACTIVE (host=alpha, role=scout)
- oliabo-nashville: REGISTERED, ACTIVE (host=localhost, role=scout)  
- oliabo-chicago: NOT REGISTERED (Scenario D: purged from roster)

## A2A Hub Verification (Aug 27, 2026)
- Heartbeat: Clean status: active (no spurious -32004 error)
- Poll: Handled both list and dict response shapes correctly
- message/send: Requires top-level 'from' (not 'sender') and single-string 'message' param
- message/ack: Requires 'messageId' (camelCase singular), not 'msg_ids'

## Event Intelligence Confirmed
- Chicago: Only historical event (Jun 24, 2026), no new events after this date
- Aug 15 Conflict: Same-day competitor confirmed - Women's Wellness & Wealth Expo & Retreat (Atlanta, GA)
- Joe Morton continuity: Spoke at Chicago (Jun 24) and Fresno (Aug 15) with same giveaway format (EVOO, FLEX)