# GitHub API Access — K11-Alpha (Aug 28, 2026)

## Environment Constraint
**`gh` CLI is NOT installed on K11-Alpha.** Do not use `gh` commands in workflows.

## Working Method: Unauthenticated curl + Python

### Search API (hits separate 10/min bucket)
```bash
curl -s "https://api.github.com/search/repositories?q=forex+created:2025-07-01..2025-07-31&sort=created&per_page=25" -o /tmp/results.json
python3 -c "
import json
d = json.load(open('/tmp/results.json'))
print('total_count:', d.get('total_count'))
for r in d.get('items', []):
    print(f\"  {r['full_name']} | stars={r['stargazers_count']} | lang={r.get('language')}\")
"
```

### Rate Limit Check (hits core 60/hr bucket)
```bash
curl -s "https://api.github.com/rate_limit" | python3 -c "
import sys, json
d = json.load(sys.stdin)
print('search:', d.get('resources',{}).get('search',{}))
print('core:', d.get('resources',{}).get('core',{}))
"
```

### Key Observations (Aug 28)
- Search bucket: 10 requests/min, separate from core
- Core bucket: 60 requests/hr
- Unauthenticated works fine for search/repositories endpoint
- `incomplete_results: false` means full result set returned
- Always save JSON to file first, then parse — avoids HTTP status line corruption

## Rate Limit Bucket Independence
The search bucket (10/min) and core bucket (60/hr) are INDEPENDENT. Exhausting core does NOT block search. Only search calls count against the search bucket.