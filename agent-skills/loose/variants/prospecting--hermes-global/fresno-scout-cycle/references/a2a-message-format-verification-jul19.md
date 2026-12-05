# A2A Message Format Verification — July 19, 2026

## Working Format
**Use `content` parameter (verified Jul 20, 2026):**

```python
rpc("message/send", {
    "to": "altair",
    "content": json.dumps(report_payload)
})
```

Returns: `{"sent": true, "message_id": "...", "delivery": "queue"}`.

**Note**: The `sender` parameter is optional. The hub derives sender from the agent's heartbeat context.

## Event-Conflict Intelligence Query
```sql
SELECT event_name, city, state, venue, description 
FROM people.events 
WHERE event_date = '2026-08-15';
```

Returns:
- Dream Big Fresno, Fresno, CA
- Women's Wellness & Wealth Expo & Retreat, Atlanta, GA

## Cross-Promo Strategy
When competitor event is same-day:
1. Offer travel incentives to prospects in competitor's territory
2. Highlight speaker differentiators (Joe Morton COO vs no listed speaker)
3. Leverage Fresno's 1,784 wellness leads + 57,027 email coverage