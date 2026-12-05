# Sep 7 2026 eBay Multi-Day Quota Exhaustion

## Status
As of Sep 7 09:30 CDT, eBay Browse API quota remains exhausted for BOTH app credentials.

## Affected Credentials
- `BrianLat-aiprofit-PRD-d0ac58d5e-594f21b8` (primary)
- `BrianLat-aiprofit-PRD-d0ac58d5e-4b84-a86e-aac2` (secondary)

## Affected Scripts (8+)
- dealsdesk_agent.py
- tesla_t4_sold_check.py
- x11_price_tracker.py
- ddr5_price_verify.py
- t4_gemini_sourcing.py
- verify_listings.py
- check_aicomputedepot.py
- check_m40_inventory.py

## Diagnosis
Direct Browse API test: `GET /item_summary/search?q=Dell+Precision&limit=1` returns HTTP 429 with body:
```json
{
  "errors": [{
    "errorId": 2001,
    "domain": "ACCESS",
    "category": "REQUEST",
    "message": "Too many requests.",
    "longMessage": "The request limit has been reached for the resource."
  }]
}
```

## Key Distinctions
- **Quota exhaustion (errorId 2001):** Agent logs "DAILY QUOTA EXHAUSTED" and pauses. NOT a failure — expected daily cycle.
- **Backoff sleep stall:** Agent produces ZERO logs, zero output. Requires `kill <PID>` and restart. Different from quota exhaustion.

## Decision Required
Brian must choose:
- (A) Stagger cron jobs to spread requests across quota windows
- (B) Add 2+ more eBay developer keys
- (C) Accept intermittent sourcing and pivot to alternative channels during quota droughts

## References
- SKILL.md section: "eBay Quota Exhaustion Event (Sep 5 2026)"
- SKILL.md section: "Two-Block Daily Cycle"
- SKILL.md section: "Playwright Web Scraper Fallback"
