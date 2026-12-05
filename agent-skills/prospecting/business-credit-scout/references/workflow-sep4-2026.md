# Business Credit Scout Workflow - September 4, 2026

## Proven Effective Approach

Based on session execution and validation, the most effective workflow for business credit prospecting combines two complementary strategies:

### Phase 1: Fresh Prospect Discovery (HN First)
- **Script:** `credit_scout_hn.py`
- **Source:** HackerNews Algolia API (comment/ask_hn/story searches)
- **Purpose:** Find recent, active entrepreneurs seeking business credit
- **Key Phrases:** "email me at", "reach me at", "contact me at", "drop me an email", "shoot me an email"
- **Result (Sep 4 session):** 3 fresh prospects inserted

### Phase 2: Historical Repository Harvest (Zero-Cost Followup)
- **Script:** `credit_scout_followup_harvest.py`
- **Source:** Cached GitHub repositories in `/tmp/bizcredit_repos*`
- **Purpose:** Mine historical contributor data from already-cloned repos
- **Advantage:** Zero re-clone cost - uses existing caches
- **Result (Sep 4 session):** 10 additional prospects from cached repositories

### Combined Effectiveness
- **Total Yield:** 13 prospects (3 HN + 10 GitHub) in single session
- **Temporal Coverage:** Recent discussions (HN) + established contributors (GitHub)
- **Recommendation:** Always run HN search first for fresh prospects, then follow with harvest script to maximize yield from existing caches

### Validation
All prospects inserted via:
1. `people.people` table with: source='credit-scout', tags=ARRAY['business_credit'], status='new'
2. `people.emails` table with: source='credit-scout', ON CONFLICT DO NOTHING
3. Rigorous email/name filtering (role-based, bot/TLD/junk/domain filters, founder grading)

This workflow supersedes earlier approaches that relied solely on HN or individual GitHub banks, providing both recency and depth.