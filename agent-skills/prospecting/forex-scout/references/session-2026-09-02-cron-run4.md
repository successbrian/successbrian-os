# Forex Scout — Sep 2 Run 4 (SEP-2018 + AUG-2018 windows)

**Result: 15 raw → 7 clean net-new** (8 junk/dup removed post-insert). 37 repos after
description pre-filter, 0 search terms rate-limited (clean full pass).

## Clean prospects (7)

| Name | Email(s) | Source repo |
|------|----------|-------------|
| Piotr Adamczyk | xeno@xeno.yt, piotr_a3@yahoo.pl | imxeno/tradingview-scraper (⭐298) |
| Valentinos Galanos | sonidelav@hotmail.com | sonidelav/GridEA (⭐52) |
| Mahmoud Shokry | msn4eg@gmail.com | MShokry/Mansour_Bot_MQL4 (⭐16) |
| Tang Zhichao | tzchao@sina.cn | tzchao/tradingView (⭐1) |
| Hendrik Goebel | hendrik-goebel@freenet.de, mail@hendrikgoebel.de | hendrik-goebel/expert-advisor-kickstart (⭐1) |
| Fadhil Paramanindo | fadhilparamanindo@gmail.com | fadhilprm/strat (⭐0) |
| Hee Ooi | heekah7@gmail.com | heekah7/ProjectS (⭐0) |

## Junk removed (8)

**Corporate emails (5):**
- Jie Qian — jie.qian@blockheaders.com (blockheaders corp)
- Jinxian Dou — jinxian.dou@office.51fanli.com (51fanli corp subdomain)
- Brian Yan — brian.yan@pelotoncycle.com (Peloton corp)
- Fadhil Paramanindo — fadhil.paramanindo@sigma.co.id (Sigma corp; gmail kept)
- Dage Wdg — dage.wdg@alibaba-inc.com (Alibaba corp + "Wdg" fragment)

**Handle/brand names (3):**
- Degennosaurus Rekt — run2devtest@gmail.com ("Rekt" slang surname)
- Data Atari — data.atari@gmail.com ("Data"/"Atari" fragment + brand)
- Quant Projects — reunisoft@gmail.com, investdatasystems@yahoo.com (brand/project name)

**Duplicate consolidation (1):** Hendrik Göbel (NFKD-stripped "Gobel") + Hendrik Goebel —
same repo owner, 2 records. Merged mail@hendrikgoebel.de into the correctly-spelled
"Goebel" record (id 287035075); deleted the "Gobel" duplicate.

## Filters hardened

- **JUNK_EMAIL_PATTERNS +=** `@blockheaders.com`, `51fanli.com` (NO @-anchor, catches
  `office.51fanli.com` subdomain), `@pelotoncycle.com`, `@sigma.co.id`, `@alibaba-inc.com`.
- **SKIP_FIRST_NAMES +=** `data`, `quant`.
- **SKIP_LAST_NAMES +=** `rekt`, `wdg`, `projects`, `atari`.

Edited via byte surgery (NOT patch/skill_manage) per the double-backslash pitfall —
all 5 domains are dot-containing patterns. Verified: py_compile OK + `is_junk_email`
asserts (all 5 → True, gmail → False).

## 2018 supply status

Yield trend 2018: 16 (MAY/APR-2019) → 9 (JAN/DEC-2018) → 6 (NOV/OCT-2018) → 7 (SEP/AUG-2018).
Still finding real traders but below the ~10 net-new exhaustion floor. **If JUL/JUN-2018
drops to <5 clean, escalate to new sources** (MQL5.com developer profiles, Mastodon fediverse,
HN Show HN via GitHub commits).

**Next windows: JUL-2018 + JUN-2018.**
