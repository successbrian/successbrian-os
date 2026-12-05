# Atlanta Scout Stale Status — Cross-Promo Opportunity Verified Jul 19, 2026

## Verification Date
July 19, 2026

## Atlanta Scout Status on Hub
```
oliabo-atlanta: host=k11-alpha, role=atlanta-scout, status=stale
registered_at: 1784250235.5725043
last_heartbeat: 1784500091.8540034 (expired - heartbeat_ttl=120)
```

## Key Finding
- **Status: stale** (not active) — indicates registered but heartbeat has expired
- **Pipeline leads: 0** — no Atlanta event pipeline built yet
- **Cross-promo opportunity remains valid** — 428 Fresno contamination leads in TX(179), NM(167), TN(25) could be routed

## Strategic Implication
Since Atlanta scout is in stale status (last heartbeat >120s ago), messages sent to it would still queue but delivery depends on next heartbeat. The cross-promo opportunity is still viable if:
1. Atlanta scout receives a re-activation directive
2. Leads are routed to it via orchestrator intervention

## Fresno Pipeline Context
- Total: 117,598 leads
- CA-only: 117,137 leads  
- Wellness CA-only: 1,784 leads
- Prospects (lead_score≥70): 144 total (123 nutritionists, 18 fitness trainers)
- MLM consultants: 8 stable

## Recommended Action
When Atlanta scout shows active status again, Fresno scout should send cross-promo message with routing information for the 428 contamination leads suitable for GA/TX/NM/TN geography.