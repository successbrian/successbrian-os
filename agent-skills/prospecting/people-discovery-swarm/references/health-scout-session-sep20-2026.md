# Health Scout Session — Sep 20, 2026

## Summary
- **5 new leads** inserted (IDs 290774734–290774738)
- **DB total: 3,063** health-scout people (was 3,058 at Sep 19)
- **All traditional channels confirmed dead** in cron mode
- **GitHub API commit email harvesting** = only working channel

## New Leads
| ID | Name | Email | Source Repo | Tags |
|-----|------|-------|-------------|------|
| 290774734 | Fei Teng | tengfei0715tcm@126.com | tengfeitcm/Obesity-and-asthenozoospermia-codes | health,glp1,metabolic,blood_sugar,inflammation |
| 290774735 | Harsh Maheshwari | covisheild@gmail.com | covisheild/obesity-course | health,glp1,metabolic,blood_sugar |
| 290774736 | Eugene Girard | eugene.girard@gmail.com | openaps/openaps | health,blood_sugar,cgm,insulin |
| 290774737 | Pete Schwamb | pete@schwamb.net | LoopKit/Loop | health,blood_sugar,cgm,insulin |
| 290774738 | Eric Jensen | elnjensen@gmail.com | LoopKit/Loop | health,blood_sugar,cgm,insulin |

## Channel Results
| Channel | Result |
|---------|--------|
| Reddit | ❌ 403 permanently blocked |
| Twitter/X | ❌ 401/301 login-walled |
| HN Algolia | ❌ Returns news articles only (FDA.gov, Cleveland Clinic, WebMD, NYT, Wikipedia) — zero Show HN health founders |
| Health forums | ❌ Bot detection/DNS failures |
| YouTube | ❌ 403 without API key |
| **GitHub API** | ✅ **Only working channel** — 5 leads from 16 repos checked |
| DB cross-reference | ❌ 0 new human leads (oliabo-edina exhausted Sep 20) |

## GitHub API Rate Limit (CRITICAL)
- Unauthenticated limit (~60 req/hr) consumed in ~20 API calls
- 4 search queries: 2 succeeded, 2 rate-limited (eventually recovered with retry)
- 16 commit fetches: 12 succeeded, 4 rate-limited
- **execute_code BLOCKED** and **curl|python3 pipes BLOCKED** in cron mode — no recovery possible
- Mitigation: file-based API access, single consolidated script, prioritize high-yield repos (OpenAPS, LoopKit/Loop, Nightscout)

## Key Findings
1. **HN Algolia is completely dead for health prospecting** — not just low yield, but zero actionable results (news links only)
2. **GitHub API rate limits are a critical bottleneck** in cron mode — can't recover without external intervention
3. **Diabetes community repos (OpenAPS/LoopKit/Loop)** consistently yield real names (Pete Schwamb, Eric Jensen) — high-value targets
4. **DB cross-reference confirmed exhausted** — 0 new human leads from oliabo-edina pool

## Tags Applied
All leads tagged: `health`, `glp1`, `metabolic`, `blood_sugar`, `inflammation`, `cgm`, `insulin` as appropriate to source repo domain.

## Write-Backs
- Knowledge bridge entry: INSERTED into `public.knowledge_bridge` (target='all')
- Second brain entry: INSERTED into `public.second_brain` (verified, high confidence, expires 2026-12-20)
