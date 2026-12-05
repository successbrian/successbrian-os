# n8n Enrichment Pipeline — $0 FL Real Estate Email Finder

Researched Cycle #215. The FL pipeline has 82 deployed leads with zero contact info. All 72 cities deployed across cycles #186-#215 need enrichment.

## Architecture

```
n8n Community Edition (self-hosted, $0)
  → Cron trigger (weekly)
    → PostgreSQL node: SELECT id, full_name, city FROM lead WHERE email IS NULL AND pipeline='real_estate' AND state='FL'
      → Apollo.io API node: POST /api/v1/people/match
        → Write-back: UPDATE lead SET email=..., phone=... WHERE id=...
```

## Free Tier Comparison

| Tool | Free Credits/Mo | Fit | Notes |
|------|----------------|-----|-------|
| Apollo.io | 100 | BEST | Could clear 82 leads in ~1 month |
| Hunter.io | 25 searches + 50 verifications | SLOW | Multi-month timeline |
| Snov.io | 50 | LOW | Insufficient for 82 leads |
| FindThatLead | 50 | LOW | Insufficient |

## n8n Setup

- Self-host on K11-Alpha: Docker Compose or direct install
- Community Edition = free, no usage limits
- PostgreSQL node connects to local `people_unified` DB
- Apollo API key from free tier signup
- Rate limit: 100/mo on free tier → pace across 4 weekly batches

## Outcome

Total cost: $0 (n8n CE + Apollo free tier). Clears 82-deep FL backlog in ~1 month. No ongoing cost after backlog cleared.
