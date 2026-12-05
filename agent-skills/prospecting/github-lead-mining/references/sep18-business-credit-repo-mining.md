# Sep 18, 2026 Business Credit Repo Mining — Session Detail

## Context
HN->GitHub username matching degraded to 0% (was 23% Sep 17). Topic-based GitHub repo mining adopted as PRIMARY validated method.

## Source Status (Sep 18)
- Reddit: DEAD (403)
- Twitter: DEAD (401)
- HN Algolia comment search: SATURATED (0/19 phrases)
- HN about-field: ~0% (DEAD)
- HN Show HN + GitHub commits: 0% this session (was 23% Sep 17)
- Topic-based repo mining: PRIMARY - 491 fresh leads from 10 repos

## Phase 1: Topic Queries (8 queries, 35s spacing)
1. business credit stars:>50 -> found repos
2. small business loan stars:>20 -> found repos
3. credit building stars:>20 -> found repos
4. business financing stars:>20 -> found repos
5. business loan app stars:>30 -> found repos
6. small business software stars:>30 -> found repos
7. business accounting stars:>20 -> found repos
8. invoice small business stars:>20 -> found repos

## Phase 2: Top 10 Repos by Stars (cloned + extracted)
Dolibarr/dolibarr (7630): 105025 contacts, 292 FRESH LEADS
ever-co/ever-gauzy (7749): 15901 contacts, 59 FRESH LEADS
metasfresh/metasfresh (2429): 40611 contacts, 58 FRESH LEADS
stripe-archive/jquery.payment (3505): 176 contacts, 37 FRESH LEADS
alirezarezvani/claude-skills (26129): 444 contacts, 30 FRESH LEADS
zapplyjobs/New-Grad-Jobs-2027 (1551): 4268 contacts, 9 FRESH LEADS
adrianhajdin/ai_saas_app (1357): 2 contacts, 1 FRESH LEAD
yukkcat/gemini-business2api (1330): 10 contacts, 2 FRESH LEADS
piratuks/invoice-builder (1187): 426 contacts, 3 FRESH LEADS
digoal/blog (8576): clone timeout, 0 leads

## Key Findings
1. Dolibarr (ERP/CRM) is highest-yield repo - 292 fresh leads from ERP community
2. ERP/invoices/payment repos dominate - business-relevant verticals yield most leads
3. Large repos work but clone slowly - digoal/blog timed out at 60s
4. Topic search discovers repos that hardcoding misses
5. 491 fresh leads from 10 repos - far exceeds HN->GitHub approach (0 fresh from 21 checks)

## Insert Results
- 15 leads inserted (IDs 290733049-290733063)
- All verified via JOIN query
- Total credit-scout people: 9,836 (up from 9,820)
