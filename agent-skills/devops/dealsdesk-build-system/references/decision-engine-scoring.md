# Decision Engine Scoring Pattern
## Aug 2, 2026 Session

### The Rule
Business rules (budget caps, cost ceilings, scoring criteria) must live in the decision engine code, not in text notes or memory. Text notes get forgotten; code enforces.

### Implementation: `dealsdesk.score_all_builds()`
PostgreSQL function in `ecosystem_central` that scores every build and returns:
- `score` — weighted composite (status × budget × ceiling rule)
- `ready_to_act` — boolean, can Brian pull the trigger now?
- `recommended_action` — human-readable next step
- `reasoning` — why this score

### $900 Build Ceiling
No build over $900 unless it's EPYC (7002/7003) or DDR5 mini (EVO-X1 class). Enforced via 0.1x penalty multiplier in scoring. Exceptions must be documented in `build_decisions`.

### Scoring Weights
- Status multiplier: components_priced/parts_ordered = 1.0, planning = 0.3, other = 0.5
- Budget multiplier: within remaining = 1.0, within monthly = 0.5, over = 0.1
- Ceiling rule: over $900 without EPYC/DDR5 = 0.1x penalty

### Usage
```sql
SELECT * FROM dealsdesk.score_all_builds() ORDER BY score DESC;
```

### Key Insight
When Brian says "these rules need to be in the decision engine," he means the scoring function. Not a comment. Not a memory note. The function that runs every time someone queries build priorities.