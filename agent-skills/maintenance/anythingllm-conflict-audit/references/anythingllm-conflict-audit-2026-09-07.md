# AnythingLLM Conflict Audit — 2026-09-07 (6am)

## New Conflict Categories Discovered

### 1. Retired Agent Names in Old Distill Files
Old `daily-distill-*.md` files enumerate every agent by name in their "Agent Details" sections. When agents are retired or renamed, these files become rosters of non-existent agents.

**Files affected (Sep 7 scan):**
- `daily-distill-2026-08-17.md` — lists blog-specialist, dead-mlm, enrichment-specialist, gundry-followers, lead-enricher, seo-specialist, monetization-specialist
- `daily-distill-2026-08-20.md` — lists blog-specialist, dead-mlm, gundry-followers, lead-capture-specialist, monetization-specialist, seo-specialist, muncheye, oliabo-followup
- `daily-distill-2026-09-05.md` — lists blog-specialist, daily-distill, daily-distill-prep, deal-desk-web, enrichment-specialist, vera-enricher, vera-enricher-soul

**Current fleet:** 19 active agents with completely different names.

**Action:** Queue as conflict for Brian — update or delete stale agent roster entries.

### 2. Stale Gateway/Fleet Counts
Old `ecosystem-knowledge-*.md` and `daily-distill-*.md` files claim exact gateway counts like "9/9 gateways UP" or "8/8 gateways UP" for specific agents.

**Files affected (Sep 7 scan):**
- `ecosystem-knowledge-2026-08-28.md` — claims "9/9 gateways UP + A2A hub OK" for oliabo-lead
- `ecosystem-knowledge-2026-08-29.md` — same claim
- `ecosystem-knowledge-2026-08-31.md` — same claim
- `daily-distill-2026-08-28.md` — claims "Fleet healthy: 9/9 gateways active"

**Current reality:** oliabo-lead has 8+ scout gateways with different architecture than the old "9/9" count suggests.

**Action:** Queue as conflict for Brian — update stale gateway counts.

## Verified Clean Patterns
- `A2A only` / `no PostgreSQL` — clean (no hits)
- `gamma-pipeline` — only in historical audit files, already flagged
- `knowledge_bridge` — correctly referenced as active system
- `.log` file-based logging — no stale file-logging references found

## Audit Commands Used
```bash
# Scan for hardware/architecture stale patterns
grep -rl "R720|DDR3 server|gamma-pipeline|mechanical dream|A2A only|no PostgreSQL" /home/successbrian/anything-llm/collector/hotdir/workspace-files/ --include="*.md" 2>/dev/null

# Scan for retired agent names
grep -rli "housekeeper|blog-specialist|lead-capture-specialist|gundry-followers|enrichment-specialist|seo-specialist|monetization-specialist|dead-mlm|content-seo" /home/successbrian/anything-llm/collector/hotdir/workspace-files/ --include="*.md" 2>/dev/null

# Scan for stale gateway counts
grep -rli "9/9 gateways|8/8 gateways|7/7 gateways" /home/successbrian/anything-llm/collector/hotdir/workspace-files/ --include="*.md" 2>/dev/null
```

## Questions Queued
- #498: Retired agents in daily-distill-2026-08-17.md
- #499: Retired agents in daily-distill-2026-09-05.md
- #500: Stale 9/9 gateway counts in ecosystem-knowledge files
- #501: Retired agents in daily-distill-2026-08-20.md
