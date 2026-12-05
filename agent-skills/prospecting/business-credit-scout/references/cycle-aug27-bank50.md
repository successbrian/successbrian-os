# Bank #50 — Mass Follow-up (Aug 27, 2026)

**Context:** Scheduled cron. HN Algolia + Dev.to + intent queries at near-zero yield
(DB saturated ~7,948 → 7,960 credit-scout rows). Chose the zero-cost path: full
follow-up harvest from ALL cached GitHub clones.

## Method
Script: `/tmp/credit_scout_50_followup.py` (driven by `/tmp/credit_scout_50_bank.json`,
161 owner/repo pairs built by walking `/tmp/bizcredit_repos*`).

Banks covered: #3 (4), #29 (8), #31 (11), #32 (7), #33 (8), #35 (12), #36 (8),
#38 (13), #39 (8), #40 (10), #41 (17), #42 (14), #43 (14), #44 (12), #45 (11),
#48 (3), #49 (1) = **161 unique repo dirs**.

Filter chain = bank46.py hardened (is_bot_email / is_university_email /
company_first_guard / name_from_email_local / split_name / founder_grade gate >=2)
+ accumulated JUNK_EXTRA from ALL banks #3-#45 to suppress company-name surnames.

## Result: 12 clean grade-3 leads (cap reached)

| id | name | email |
|----|------|-------|
| 270513839 | Antonio Pitasi | antonio@pitasi.dev |
| 270513840 | Aofei Sheng | aofei@aofeisheng.com |
| 270513841 | Ariel Weisberg | ariel@weisberg.ws |
| 270513842 | Arkadiusz Drabczyk | arkadiusz@drabczyk.org |
| 270513843 | Armaan Tobaccowalla | armaan@tobaccowalla.com |
| 270513844 | Arthur Khashaev | arthur@khashaev.ru |
| 270513845 | Artur Wierzbicki | artur@arturwierzbicki.com |
| 270513846 | Artur Shaik | artur@shaik.link |
| 270513847 | Ash Kyd | ash@kyd.com.au |
| 270513848 | Aurélien Grimpard | aurelien@grimpard.net |
| 270513849 | Austin Burdine | austin@burdine.me |
| 270513850 | Avery Gottesman | avery+github@gottesman.family |

All 12 grade-3 (surname in personal domain = strongest owner/founder signal):
independent consultants, agency owners, indie devs with their own domain.

**Stats:** 32,985 unique valid emails → 5,942 founder-grade candidates (grade>=2)
→ 12 inserted, 119 skipped-as-existing (cap=12).

## Notes for future cycles

- The mass follow-up tail is now ~5,900 founder-grade candidates un-inserted across
  the 161 cached clone dirs. A higher cap (or multiple cap-bumping runs) will keep
  yielding grade-3 leads with **zero re-clone cost** as long as the cache dirs
  persist on disk. The cache dir walk (`/tmp/credit_scout_50_bank.json` builder)
  is reusable.
- The top-of-tail grade-3 leads are now mostly A- names (Antonio, Aofei, Ariel, ...);
  follow-up runs will surface B-Z grade-3 in alphabetical-email order.
- A more useful cap tier: cap=10 per cron keeps run time predictable, but the
  `MAX_INSERT` parameter is a single integer — bump to 25+ if cron's runtime budget
  is generous.
- The `Avery Gottesman` `+github` alias is legitimate (folder aliasing pattern, not
  throwaway). Kept as inserted; if validation flags it later, remove the `+github`
  suffix when sending.
