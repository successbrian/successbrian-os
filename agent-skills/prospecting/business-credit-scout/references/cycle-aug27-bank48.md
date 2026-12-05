# Cycle Aug 27 — Bank #48 + Medusa follow-up

**Context:** Scheduled cron run — Business Credit Scout, "Find 5-10 prospects with names + emails. Check Reddit, Twitter, business forums." Per skill methodology, Reddit/Twitter/LinkedIn/Google are blocked/saturated; working sources are HN Algolia API, Dev.to API, and GitHub repo mining.

## Method run order (parallel)
1. **HN email-phrase sweep** (`credit_scout_sweep.py`) — phrases "my email is"/"reach me at"/etc × relevance+wide-recency+hired threads; 1694 unique authors → 1 new lead.
2. **Freshpass** (`credit_scout_freshpass.py`) — fresh HN intent queries + Dev.to article scan with website email scrape; 648 HN authors + 88 Dev.to authors → 3 new leads.
3. **GitHub bank #48** (`mine_business_credit_v48.py` in /tmp) — NEW business OSS repos not in any bank: trytond (ERP), opencats (ATS), sentrifugo (HR) → 15 new leads. Note: yetiforce/solidus/medusa/barassistant/floreant-pos all CLONE_FAIL:REPO_GONE (wrong org name).
4. **Medusa follow-up** — discovered correct org `medusajs/medusa` (2127 refs; `medusa/medusa` is wrong). One-off mine of /tmp/bizcredit_repos49 → 15 new leads.

## Results

| Source | Leads inserted | IDs |
|--------|---------------|-----|
| HN email-phrase sweep | 1 | 269824434 |
| Dev.to scan (freshpass) | 3 | 269824796, 269824805, 269824806 |
| GitHub bank #48 (trytond + opencats + sentrifugo) | 15 | 269824843–269824857 |
| GitHub medusa (medusajs/medusa) | 15 | 269824954–269824976 |
| **Total** | **34** | |

All 34 rows have a matching `people.emails` row, tags={business_credit}, unique emails (insert() email-dedup enforced). 33 status='new', 1 status='enriched' (Joseph Ilive).

## Quality
- **Grade 3** (surname-in-personal-domain, highest founder-confidence): 11 leads — e.g. `h.goebel@goebel-consult.de`, `mathiasb@behrle.dyndns.org`, `max@holtzberg.de`, `robin@baumgartners.ch`, `sergey@datsevich.de`, `daniel@beck.win`, `niel@nielswart.com`, `victor@victorfrunza.ca`. These are independent consultants / agency owners / indie devs with their own domain.
- **Grade 2** (Gmail with name-pattern local part): 23 leads — indie e-commerce devs, ERP consultants, freelancers.

## Bank #48 repos (one-off /tmp script)
| Repo | Status | Author lines |
|------|--------|--------------|
| sentrifugo/sentrifugo | ok | 54 |
| tryton/trytond | ok | 8736 |
| opencats/opencats | ok | 1162 |
| medusajs/medusa | ok | 29600 |
| yetiforce/yetiforce | REPO_GONE | — |
| solidus/solidus | REPO_GONE | — |
| barassist/barassistant | REPO_GONE | — |
| floreant/floreant-pos | REPO_GONE | — |
| medusa/medusa | REPO_GONE | — |

**Correct org names for future banks:** `medusajs/medusa` (NOT `medusa/medusa`). `solidus/solidus` and `yetiforce/yetiforce` need re-checking — the canonical org may have changed.

## Notes
- HN email-phrase sweep and freshpass intent queries confirmed near-zero net-new yield (DB saturated at ~7800 credit-scout rows). GitHub repo mining remains the high-yield source.
- `medusajs/medusa` is now heavily mined (305 valid emails → 216 founder-grade candidates, 15 inserted). Email-dedup in insert() prevents re-insertion. ~200 grade-2/3 candidates remain un-inserted (MAX_INSERT=15 cap) for future follow-up passes.
- Repo-dedup via `list_mined_repos.py` only tracks `credit_scout_github_bank*.py` files — one-off /tmp scripts are NOT tracked. Always run `python3 list_mined_repos.py owner/repo` before banking to avoid wasted re-mines.
