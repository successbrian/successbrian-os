# Business Credit Scout — Aug 10, 2026 Session

## Summary

**7 leads added** | DB total: 84 → 91 credit-scout records | Yield: 2.3%

## Pipeline Stats

| Metric | Value |
|--------|-------|
| HN query terms used | 25 across 4 rounds |
| Unique authors surfaced | ~350 |
| Profiles checked | ~300 |
| Emails found | 8 |
| GitHub verified names | 7 |
| Duplicates filtered | 2 (Mark Davis/davismwfl, Damian Nicholson/daegloe) |
| Net yield | 7 leads (2.3%) |

## Key Discovery: HN Comment Pool

The `tags=comment` parameter on Algolia surfaces a **different user pool** than `tags=ask_hn,story`. Comments yielded 4 of 7 leads (57%) this cycle:

| Lead | Email | HN User | Pool |
|------|-------|---------|------|
| Isaac Kearse | isaac@triplezero.com.au | prawn | comments |
| Alex Gaynor | alex@mobilefolk.com | alex_c | comments |
| Zachary Cohn | zaccohn@gmail.com | zacharycohn | comments |
| Levi McCallum | levi@leviaul.com | derefr | comments |
| Paul Brian | paul@mikadosoftware.com | lifeisstillgood | stories |
| Tim Collinson | trcollinson@gmail.com | trcollinson | stories |
| Casey Rodarmor | casey@vgbnds.co | caser | stories |

## Failed Approach: GitHub Bio Search

Searched GitHub for users with business credit/funding keywords in bios. Results:
- 5 queries (`business credit type:user`, `business funding type:user`, etc.)
- 50 unique users surfaced, 23 with real names
- **0 emails found** — all were company accounts or had no public contact info
- Burned ~50 API calls (contributing to rate limit exhaustion)
- **Verdict: DO NOT USE.** The GitHub Search API cannot find personal emails.

## Rate Limit Hit

GitHub API 60/hr unauthenticated limit exhausted mid-cycle. Commit email extraction for bio prospects was blocked. Lesson: prioritize GitHub calls for cross-referencing confirmed HN emails, not speculative profile discovery.

## Query Terms Used (All 25)

Round 1 (posts): business credit card, small business loan, need business funding, business bank account, llc vs corporation, quit job start business, first business launched, sole proprietor llc, business credit vs funding, how to get business loan

Round 2 (posts): raise capital small business, seeking investor startup, looking for cofounder, business line of credit, startup funding, business credit building, ecommerce business funding, saas funding

Round 3 (comments): business credit card, small business loan, need business funding, business line of credit, startup funding

Round 4 (comments + posts): business funding, get a business loan, need capital business, business credit score, startup credit card, business financing, EIN business credit, SBA loan, merchant cash advance, business line credit (comments); business loan, business capital, fund my business, small business start, business expenses, revenue business, entrepreneur funding, bootstrap vs funding, side business, full time business (posts)

## Known Emails Added

New HN users with confirmed emails (added to exclusion list):
- `mbet10` — has email (mikebet10@gmail.com) but no GitHub real name (GitHub profile exists but has no name field)
- `prawn` → Isaac Kearse
- `alex_c` → Alex Gaynor
- `zacharycohn` → Zachary Cohn
- `davismwfl` → Mark Davis (already in DB as msv_relative — excluded)
- `derefr` → Levi McCallum
- `lifeisstillgood` → Paul Brian
- `trcollinson` → Tim Collinson
- `caser` → Casey Rodarmor

## DB IDs Assigned

| ID | Name |
|----|------|
| 234912540 | Isaac Kearse |
| 234912541 | Alex Gaynor |
| 234912542 | Zachary Cohn |
| 234912558 | Levi McCallum |
| 234912578 | Paul Brian |
| 234912579 | Tim Collinson |
| 234912580 | Casey Rodarmor |
