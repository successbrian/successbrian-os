# Session 2026-08-01 — Major System Build

## New Subsystems

### BUILD TRACKING (dealsdesk.builds)
12+ builds tracked with mobo, cpu, ram_goal, estimated_cost, workloads. Query at session start:
```sql
SELECT priority, name, status, estimated_cost, motherboard, cpu, ram_goal 
FROM dealsdesk.builds ORDER BY priority, id;
```
Build items track component status: needed → priced → in_hand → installed. Build decisions log every choice with audit trail. Build workloads are separate rows — query "who handles AnythingLLM" across all builds.

### PRICE VERIFICATION PIPELINE
Three tiers, free tools first:
1. Penny Pre-Verify (hourly, $0) — SearXNG eBay sold comps for unverified listings
2. Gemini Verify (4am, limited credits) — Reads actual Craigslist page via URL, compares to database
3. Penny Monitor (every 6hrs, $0) — Checks verified listing URLs still live

Quality badges: SOLD(14) = sold comps, ASK(23) = asking only, est = estimate, NEEDS GEMINI = unpriced.

### FRAUD DETECTION (dealsdesk.fraud_check)
Auto-classifies: SCAM → TOO GOOD → SUSPICIOUS → GOOD DEAL → CLEAN. Cross-references prices. Flags 50%+ gaps.

### FINANCIAL (dealsdesk.transaction_journals)
Double-entry — sum must be zero. Debit (assets/expenses) = positive. Credit (revenue) = negative. Stream revenue tracked per month with computed net_profit.

### SUPPLIER INVENTORY
Cron scrapes eBay stores every 6hrs. Core 4 Solutions (Eden Prairie, 20 min, 18.7K items). wheelerdealerinc (42K items, EPYC specialist).

### BUILD SCORING (dealsdesk.score_all_builds())
Weights: strategic_value × readiness × budget_fit. Re-evaluates on every call.

## Critical Rules Learned

1. **NO MARKDOWN FILES.** Everything in databases + AnythingLLM. No BUILD_TRACKER.md pattern.
2. **NO OUTREACH WITHOUT BRIAN.** Draft only. Status='draft'. Brian makes the call.
3. **DATABASE PRICING MAY BE TEST DATA.** Cross-reference before acting. DealsDesk left stale data.
4. **CL SCRAPER TITLES ARE GARBLED.** City names prepended. Verify manually before acting on CL pricing.
5. **ONE QUESTION AT A TIME.** Never kill ideas. Investigate why before dismissing.
