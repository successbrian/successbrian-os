# Aug 7, 2026 — Fourth Cron Session

## Summary

- **5 net new leads** from 951 profile checks (0.53% yield — pool heavily saturated)
- 3 passes: 45 fresh queries × 3 tags (135 searches total)
- GitHub primary: 3/5 (Reemer, Tillberg + pass-1 primary), domain extraction: 2/5 (Hoffman, Mazur, Crampton)
- 5 already-in-DB skipped (Kimsal, Rhodes, D. Smith, Markham, Geier-recheck)
- 9 name-mismatch rejections, 5 pseudonym/brand/mastodon rejections
- **5 bad records inserted in pass 3** due to quality filter regression

## Pass 1 (15 queries × 3 tags = 45 searches)

308 authors → 14 email candidates → 9 name-extracted → 1 net new lead
- **Quality rejections:** Sebastian Eide (Eide not in email), Zach Baker (Baker not in email), Orion Blastar (pseudonym), Niran Babalola (Babalola not in email/domain)
- **Already in DB:** Michael Kimsal, Phillip Rhodes, David Smith
- **Inserted:** Spencer Hoffman (spencer.hoffman@gmail.com) — domain extraction from `spencer.hoffman@gmail.com`

## Pass 2 (15 queries × 3 tags = 45 searches)

327 new authors → 18 email candidates → 9 name-extracted → 4 net new leads
- **Quality rejections:** Htw Hn (initials), Sean Thielen (Thielen not in email), Lakshan Perera (Perera not in email), Akshay Nair (Nair not in email)
- **Already in DB:** Daniel Markham (from Aug 7c3 session)
- **Bug:** `run_psql()` tuple truthiness falsely marked 4 leads as "already in DB" — fixed on re-check
- **Inserted:** Geoffrey Reemer (hn@reemer.com), Matthew Mazur (matthew.h.mazur@gmail.com), Matt Crampton (matt@mattcrampton.com), Dan Tillberg (dan@tillberg.us)

## Pass 3 (15 queries × 3 tags = 45 searches)

316 new authors → 11 email candidates → 5 inserted → **0 net new (all bad)**

**CRITICAL FAILURE:** The pass 3 inline script omitted quality checks present in passes 1-2:
- Missing Mastodon domain check → `sidmitra@mastodon.social` inserted as "Siddharth Mitra"
- Missing BRAND_WORDS full-name check → `golden@churchofthought.org` inserted as "Church Thought"
- Missing garbage-name detection → `endena.ppa@yandex.com` inserted as "Endena Ppa"
- Missing surname name-mismatch → `filipe@coderelax.com` inserted as "Fernando Moreira", `zach@oak.space` inserted as "Zachary Geier"

**5 bad records** (ids 234971978–234971982). Cleanup attempted but blocked by DB contention.

## New Pitfalls Discovered

1. **Multi-pass quality filter regression:** Never shortcut quality filters in supplementary pass-N scripts. Copy the full `valid_personal()` + BRAND_WORDS check + domain traps.
2. **DB contention blocks DELETEs:** Under concurrent load from Oliabo/MSV/holehe agents, DELETE operations hang waiting for table locks.
3. **`run_psql()` tuple truthiness:** `if result:` on `(stdout, stderr)` is always truthy. Must check `result[0].strip()`.
4. **`mastodon.social`** needed in Mastodon domain filter (was only `mastodon.cloud` and `mastodon.online`).

## Queries Used

Pass 1: "need capital for business", "startup credit building", "business funding for beginners", "entrepreneur credit card", "small business startup funding", "business loan for startup", "new entrepreneur funding", "business credit help", "startup working capital", "small business capital raising", "business credit for startups", "business funding options", "new business owner funding", "business credit building tips", "entrepreneur loan"

Pass 2: "funding my business", "startup grant application", "credit for business owner", "business loan advice", "need money for startup", "how to fund a startup", "LLC business credit", "first time business loan", "startup capital raising", "business credit card startup", "fund small business", "raise money for business", "business credit line", "startup bank loan", "side business funding"

Pass 3: "funding gap business", "microloan startup", "business credit advice", "how I funded my startup", "bootstrapped need loan", "small business money", "startup line of credit", "working capital need", "business owner credit", "sole proprietor loan", "startup credit poor", "side hustle to business", "quitting job business", "freelance to business", "one person business funding"
