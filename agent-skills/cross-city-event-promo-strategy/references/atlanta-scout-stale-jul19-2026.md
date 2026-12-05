# Cross-City Scout Stale Status Reference — Jul 19, 2026

## Atlanta Scout Status Update
```
oliabo-atlanta: host=k11-alpha, role=atlanta-scout, status=stale
```

**Status staleness means:** Agent is registered on hub but last heartbeat exceeded TTL (120s ago).

## Key Update (Jul 19, 2026)
- Atlanta scout is **registered but stale** (not actively heartbeating)
- Pipeline leads: **0** (confirmed empty)
- **Cross-promo opportunity still valid** for contamination leads in TX(179), NM(167), TN(25)

## Stale vs Offline vs Active Distinction
| Status | Meaning | Message Delivery |\n|--------|---------|-----------------|\n| Active | Heartbeating within TTL | Immediate queue delivery |\n| Stale | Registered, heartbeat expired | Queued but undelivered until next heartbeat |\n| Offline | Never registered or fully purged | Messages may queue or return error |\n\n## Action Items
When Atlanta scout becomes active:
1. Fresno scout sends cross-promo message with contamination routing
2. Include Fresno metrics: 117,598 total, 1,784 wellness CA-only, 144 prospects

## Stale Detection Pattern
```bash
curl -s -X POST "http://100.118.196.66:18087" -H "Content-Type: application/json" -d '{"jsonrpc":"2.0","method":"agents/list","id":1}'
# Check: if "status": "stale" then heartbeat expired
```