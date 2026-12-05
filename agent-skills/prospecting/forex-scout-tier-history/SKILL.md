---
name: forex-scout-tier-history
description: "Tier 1-98 run logs for forex-scout. Read on demand."
type: reference
---

# Forex Scout — Tier History (Tiers 1–97)

Session-by-session tier detail. The main `forex-scout` SKILL.md is capped at 100K; long tier logs live here.

## Conventions

- **Tier numbers** are monotonically increasing per cron run. Each tier = one cron invocation.
- **Window** = GitHub `created:YYYY-MM-DD..YYYY-MM-DD` range used as the search filter.
- **Result** = net-new prospects written to `people.people` with `source='forex-scout'`.
- **IDs** = range assigned by `people.people_id_seq`.

## Tier Log (most-recent-first)

### Tier 111 (Sep 2, 2026 cron Run 6 — 15 raw → 11 clean, MAY/APR-2018 WINDOW)

**Result: 15 raw → 11 net-new clean (4 junk removed post-insert, IDs 287446378–287446440).**
MAY-2018 + APR-2018 windows mined via 13 terms → 39 repos processed (sorted by stars desc).
1 term RATE LIMITED (`ichimoku` MAY-2018) — re-checked = 1 repo (`davenotton/Backtesting`),
empty repo (0 commits), 0 viable. No re-run needed.
**4 junk removed post-insert:** Angular Cli (`angular-cli@angular.io` — Angular CLI bot),
Khanh Vietis (`khanh_vietis@cloupack.jp` — Cloupack Inc Japan corporate employee),
Sean Gordon (`sean@debian-laptop.markhome` — fake-TLD localhost hostname), Zhelninskiy Daniil
(`webmailexec@gmail.com` — name/email mismatch, handle email). Also removed Peter Malkin's
secondary `petermalkin@google.com` corporate email (kept person + personal gmail).
**Script hardened:** JUNK_EMAIL_PATTERNS += `@angular.io`/`@cloupack.jp`/`.markhome$` (via
byte surgery, NOT patch — dot-containing patterns). 127 total patterns now. 2018 supply
thinning hard (39 repos, 11 clean — below the ~10 exhaustion floor but still real traders).
**Next windows:** MAR-2018 + FEB-2018.

### Tier 110 (Sep 2, 2026 cron Run 5 — 12 raw → 10 clean, JUL/JUN-2018 WINDOW)

**Result: 12 raw → 10 net-new clean (2 junk removed post-insert, IDs 287327905–287343919).**
JUL-2018 + JUN-2018 windows mined via 13 terms → 38 repos processed (sorted by stars desc).
1 term RATE LIMITED (`forex-bot` JUN-2018) — re-checked 0 viable (handle-only author).
**2 junk removed:** Tran Son (`t.son@verve-inc.jp` corporate — Verve Inc Japan employee),
Eric Mercado (`eric.m.mercado@gmail.com` — `BitsoScalper` repo = Bitso crypto exchange, not forex).
**Script hardened:** REJECT_REGEX += `bitso`; JUNK_EMAIL_PATTERNS += `@verve-inc\.jp`.
**Quality note:** rising LOW-intent share — 2 UK-university student TradingView projects
(`@my.northampton.ac.uk`) + naver handle-owner + unclear `skim.market` repo. Kept (deliverable
personal emails) but flagged LOW. 2018 supply thinning (38 repos) but still above exhaustion
floor. **Next windows:** MAY-2018 + APR-2018.

### Tier 109 (Sep 1, 2026 cron Run 20 — 18 raw → 16 clean, NOV/OCT-2019 WINDOW)

**Result: 18 raw → 16 net-new clean (2 corporate removed post-insert, IDs 285383744–285406782).**
NOV-2019 + OCT-2019 windows mined via 13 terms → 45 repos processed (sorted by stars desc).
2 search terms RATE LIMITED (`metatrader-ea`, `mql5-ea` in OCT-2019) — manual re-check confirmed
0 new: `metatrader-ea` = 1 repo (`rahulpower2012/bigCandle`, already processed in-run), `mql5-ea`
= genuinely 0 results. Under-mine resolved, no re-run needed.

**2 corporate removed:** Hitoshi Harada (`hitoshi@alpaca.markets` — Alpaca founder/CTO work email,
from `umitanuki/scalp`), Andrejs Doronins (`andrejs.doronins@mgm-tp.com` — broker corporate domain,
duplicate of Andrey Doronins kept via `andrey.doronins@hotmail.com`). Both are employee/company
domains, not individual-trader personal emails.

**Script hardened:** JUNK_EMAIL_PATTERNS += `@alpaca.markets`/`@mgm-tp.com`. Verified via
`is_junk_email` (alpaca→True, mgm-tp→True, gmail→False) + py_compile + WINDOWS import.

**⚠️ 2019 supply thinning:** 45 repos total (vs 74–93/cycle through 2020). Yield still held
(16 net-new, above the ~10 exhaustion floor) but the window pool is shrinking. Next windows:
SEP-2019 + AUG-2019. If a 2019 window drops below ~10 net-new, the GitHub monthly-window source
is at genuine exhaustion — escalate to new sources (MQL5.com developer profiles, Mastodon
fediverse, HN Show HN via GitHub commits).

### Tier 108 (Sep 1, 2026 cron Run 19 — 26 raw → 23 clean, OCT/SEP-2020 WINDOW)

**Result: 26 raw → 23 net-new clean (3 junk removed post-insert, IDs 285033328–285033381).**
OCT-2020 + SEP-2020 windows mined via 13 terms → 74 repos processed (sorted by stars desc).
3 search terms RATE LIMITED in OCT-2020 (`carry-trade`, `order-block`, `ichimoku`) — manual
re-check confirmed 0 viable: carry-trade genuinely 0 results; order-block returned only
non-forex (blockchain/A*/8-puzzle/CS344/protein-clustering) which the pre-filter would reject;
ichimoku returned 3 repos (Daniil-Budnik/Ichimoku_Indicator, Clement44/Strategy-Ichimoku,
florian-tmsp/Trading_ichi) all `@users.noreply.github.com` or handle-only → 0 prospects.

**3 junk removed:** Suhang Web (author "杭州蘇小小" Chinese name → NFKD-stripped to empty → fell
back to email `suhang_web@163.com` → "Web" fragment surname), Shibisuriya Work (author name was
the EMAIL `shibisuriya@facilio.com` → "Work" fragment surname), Neves Guilherme (author
"Neves, Guilherme" comma-reversed → "Neves Guilherme" + `@monsanto.com` corporate).

**Script hardened:** SKIP_LAST_NAMES += `web`/`work` (fragment surnames); JUNK_EMAIL_PATTERNS +=
`@agrometrics.com`/`@tintash.com`/`@gwave.io`/`@puzzle.ch`/`@eightfour.de`/`@monsanto.com`
(corporate employee domains that slipped). Verified via `is_junk_email` + `infer_name` test
cases + py_compile. **2020 supply fully mined (all 12 months JAN–DEC-2020 done). Next windows:
NOV-2019 + OCT-2019** — the entire JAN-2020 → SEP-2026 span is now exhausted; 2019 and earlier
are untapped. 2020 yield trend: 19 (DEC/NOV) → 23 (OCT/SEP) — thinning but still productive.
⚠️ If 2019 yield drops below ~10 net-new, the GitHub monthly-window source is approaching
exhaustion — evaluate new sources (MQL5.com developer profiles, Mastodon fediverse, HN Show HN
via GitHub commits).

### Tier 107 (Sep 1, 2026 cron Run 18 — 28 raw → 19 clean, DEC/NOV-2020 WINDOW)

**Result: 28 raw → 19 net-new clean (9 junk removed post-insert, IDs 285030736–285030792).**
DEC-2020 + NOV-2020 windows mined via 13 terms → 93 repos processed (sorted by stars desc).
2 search terms RATE LIMITED (`metatrader-ea`, `mql5-ea` in DEC-2020) — re-checked in a focused
follow-up re-run: 0 additional prospects (metatrader-ea genuinely 0 results; mql5-ea = 1 repo,
no clean email). Windows fully mined; 2020 supply still yields ~19 clean/prospect.

**9 junk removed:** Elyse Kriegel (profile name vs `esamkriegel@gmail.com` mismatch), Hudson
Nguyen (`@somotsoftvn.com` corporate), Rikard Karlsen (name vs `perian.forod@gmail.com`
mismatch), Taylor Johnson (name vs `taylor.mcminn@gmail.com` mismatch), Mason Stooksbury
(`@saic.com` corporate), Ernesto Lowy (`@ebi.ac.uk` institutional), Patrick Sy (`@get-it.us`
corporate), Attila Szuts (`@brokerchooser.com` corporate — note: forex-industry company but
corporate domain), Phatcharaphon Kh (`Kh` fragment surname from `phatcharaphol@outlook.com`).
Also removed `aaaasdasdaaa@gmail.com` burner email from Hongmin Li (kept person +
`li.hongmin.xa@alumni.tsukuba.ac.jp` email).

**Script hardened:** JUNK_EMAIL_PATTERNS += `@somotsoftvn.com`/`@saic.com`/`@ebi.ac.uk`/
`@get-it.us`/`@brokerchooser.com`; SKIP_LAST_NAMES += `kh`. **⚠️ Name/email mismatch still not
auto-detected:** 3 of 9 junk were git-author-name-priority mismatches (git-name surname ≠ email
local-part). The "email is authoritative" rule is documented but NOT enforced in `infer_name()`.
Consider adding a mismatch guard: reject when git-name surname is absent from the email
local-part AND vice-versa. **Next windows:** OCT-2020 + SEP-2020.

### Tier 106 (Sep 1, 2026 cron Run 17 — 43 net-new, FEB/JAN-2021 WINDOW)

**Result: 43 net-new (6 junk removed post-insert, IDs 284837948–284838027).**
FEB-2021 + JAN-2021 windows mined via 13 terms → 107 repos processed (sorted by stars desc).
**0 RATE LIMITED** (clean full pass). Strong yield — 2021 supply NOT exhausted (contradicts the
earlier "if AUG/JUL-2021 <10" exhaustion warning; 2021 windows are still rich).

**6 junk removed:** Goxr Studio (GOXR3PLUS STUDIO handle → "Studio" company suffix), Nh Dinh
(profile "Cảnh Dinh" — "Nh" fragment from mangled email local), Ingf Ivan (Chinese author "尹锋"
→ NFKD stripped to empty → "Ingf" fragment from email), Qhuy Phm (Vietnamese fragments, "Phm"
missing vowel), Wood Yjaden (author "Lazaraaus" handle + "Yjaden" non-name surname), Nathan
Griffith (NON-FOREX repo: ngriffith29/de-scalper = GIS web scalper, student @student.egcc.edu).

**Script hardened:** SKIP_FIRST_NAMES += nh/ingf/qhuy; SKIP_LAST_NAMES += studio/phm/yjaden;
SCALPER_NONFOREX_REJECT += gis/web-scalp/de-scalp/de-scaler/decaler (GIS/web "de-scalper" repos
are web-scraping scalpers, not forex). **Next windows:** DEC-2020 + NOV-2020.

### Tier 105 (Sep 1, 2026 cron Run 16 — 33 net-new, APR/MAR-2021 WINDOW)

**Result: 42 raw → 33 net-new clean (9 junk removed post-insert, IDs 284562313–284638374).**
APR-2021 + MAR-2021 windows mined via 13 terms → 105 repos processed. 0 search terms RATE
LIMITED (clean full pass). 2021 windows still productive (105 repos, no exhaustion signal).
**9 junk removed:** Tantay Lou (corporate @netsuite.com + reversed surname "Katrina Tantay"
already inserted as separate record), Nguyentranhoan Mr ("Mr" title as surname), Yasnov One
("One" handle surname), Jean Pougetoux (@dl151219k invalid no-TLD domain), Ta Danial
(ta.danial@ reversed-name fragment), Ryan Pridgen (@dish.com corporate), Ovidiu Ostoia
(@intel.com corporate), Debasish Jena (@spglobal.com corporate), Nguyen Thanh (@miyatsu.vn
corporate). **2 accent/handle name-fixes:** Matia Etina→Matia Rasetina (author "Matia
Rašetina" — diacritic split mid-word), Juan Micayael→Juan Ardissone (author "Juan Ardissone
(micayael)" — parenthetical handle picked as surname).
**Script hardened:** JUNK_EMAIL_PATTERNS += @intel/@dish/@spglobal/@netsuite/@miyatsu.vn +
`@[a-z0-9]+$` (single-label/no-TLD domain); SKIP_FIRST_NAMES += `ta`; SKIP_LAST_NAMES +=
`mr`/`one`; `infer_name()` now strips parenthetical `(handle)` from author name AND applies
NFKD accent normalization (unicodedata) BEFORE tokenizing — this permanently fixes the
recurring diacritic-split pitfall (Rašetina→Etina, Glé→Gle, Mário→Rio). Verified 11 test
cases via py_compile + re.compile. **Next windows:** FEB-2021 + JAN-2021.

### Tier 104 (Sep 1, 2026 cron Run 15 — 28 net-new, JUN/MAY-2021 WINDOW)

**Result: 39 raw → 28 net-new clean (11 junk removed post-insert, IDs 283996088–283996143).**
JUN-2021 + MAY-2021 windows mined via 13 terms → 98 repos processed. 2 search terms
RATE LIMITED (`mql5-ea` and `tradingview` in JUN-2021) — minor under-mine, note-only.
**Root cause of junk:** ambiguous `scalper` term pulled in non-forex scalping repos
(ticket/retail/game/ecommerce) + crypto-exclusive repos (binance/uniswap). **11 removed:**
Hadley Wickham (famous R dev, not a trader), Jacob Clayden (Currys-Scalper retail),
Michael Johnson + Randon Russell (Ticket-Scalper concert bots), Jason Chang (MapleRankingScalper
game + @sizztech.com corporate), Baru Hegde (product-scalper ecommerce), Facundo Gandolfo
(@mercadolibre.com corporate + binance bot), Roberto Db ("Db" fragment surname), Hunter Us
("Us" fragment), Jeonghun Ban (binance-trading-api-wrapper crypto), Juanjo Chust
(uniswap-tradingview crypto). **2 accent-fixed:** Romain Glé→Gle, Mário Prada→Mario Prada
(re.findall splits mid-word on diacritic — `Mário` → `M`+`rio` → "Rio"). **FK note:** the
enrichment pipeline's `holehe_task_generator` auto-created a pending `holehe_enrich` task for
each new person within ~10 min — delete `people.tasks` rows before `people.people` (the
`tasks_person_id_fkey` fires first, same as documented).
**Script hardened:** `SCALPER_NONFOREX_REJECT` guard added to `is_forex_repo()` (scalp word +
ticket/currys/bestbuy/maple/product/concert/yelp/etc. context → reject); crypto exchanges
(binance/uniswap/bybit/coinbase/ftx/kraken/poloniex) added to REJECT_REGEX. Verified 11 test
cases. **Next windows:** APR-2021 + MAR-2021 (2021 supply still productive: 28 net-new).

### Tier 103 (Sep 1, 2026 cron Run 14 — 27 net-new, AUG/JUL-2021 WINDOW)

**Result: 27 net-new clean prospects (64 raw → 37 junk cleaned, IDs 283994255–283994430)**.
AUG-2021 + JUL-2021 windows mined via 13 terms (after dropping `xau`) → 144 repos processed.
**Root cause of 58% junk rate:** bare `xau` term matched X11 `libXau`/`xauth` + `xaut`
(Tether Gold token) repos in 2021 windows → OSS maintainer corporate emails (FreeBSD/NetBSD/
RedHat/SUSE/Mandriva/linux-m68k). **Fix:** removed `xau` from SPECIFIC_TERMS (gold coverage
preserved via `xauusd`/`gold-ea`/`gold-trading`/`gold-scalper`); REJECT_REGEX += xauth/libxau/
xaut/xaur/xaub/xaup/xauh/xaun; JUNK_EMAIL_PATTERNS += 21 corporate/OSS domains (@ibm/@redhat/
@suse/@intuit/@arturia/@armory/@wavebridgelabs/@hellocld/@marsworks/@greenfield-br/@openet/
@dotcomintl/@mentormate/@dronecode/@netbsd/@freebsd/@linux-m68k/@mandriva/@reinform/
@student.codam.nl/@doolittle.boa.org). SKIP_FIRST_NAMES += trading/smiltnieks/mujoko/anvar/dr/
davidazzi/azurekn/engelbert. SKIP_LAST_NAMES += iii/private/mri/master/art/personal/rez/xaut/
ibm/ght. **MSV note:** `personal_connections` rows in the run's ID range were `source='msv_scraper'`
(enrichment pipeline), NOT forex-scout — left intact. **Next windows:** JUN-2021 + MAY-2021.
`xau` was productive for AUG-2025 (Tier 97) but net-negative for 2021 windows.

### Tier 102 (Aug 31, 2026 cron Run 8 — 22 net-new, APR/MAR-2022 WINDOW)

**Result: 22 net-new (48 raw → 26 junk cleaned, IDs 282752341–282752427)**. APR-2022 + MAR-2022 windows mined via 14 targeted terms → 163 repos processed (sorted by stars desc). 2022 windows STILL productive (no exhaustion). **Junk cleaned (26):** 8 corporate employee emails (@fx168group.com, @w3.org, @starsgroup.com, @amazon.com, @comarch.com, @openfin.co, @paradise-soft.com.tw, @gecko.rent), 1 offensive handle (`Nigga Point` nigga.point@mail.ru), 1 false-positive repo (w3c/xaur = XML Accessibility — `xau` term matched `xaur`, not forex), handle/company names (`Finance Labs`, `Olzy Innovation`, `Cerebrux Gr`, `Polux Brayz`, `Devmood Business`), fragment surnames (`Nchez`=Sánchez with á stripped, `Ski`=Polish -ski, `Tw`=Taiwan, `Hi`, `Gr`=Greece TLD, `Point`), Thai prefix `Ai` first name (ai.thanet@gmail.com), `develop@lumtu.de` role email + `Ller` fragment, and 4 handle-email mismatches (clean name but pure-handle email). **New filters added to v4.py:** 9 corporate domains + `develop@` role prefix → JUNK_EMAIL_PATTERNS; `nigga`/`finance`/`olzy`/`devmood`/`polux`/`cerebrux` → SKIP_FIRST_NAMES; `labs`/`innovation`/`nchez`/`ski`/`tw`/`hi`/`point`/`gr` → SKIP_LAST_NAMES. **Note:** `xau` term produces false positives (xaur/xauty/xaufe = XML-accessibility/university/spam-farm repos) — consider dropping `xau` or adding a word-boundary match. **Next windows:** FEB-2022 + JAN-2022.

### Tier 101 (Aug 31, 2026 cron Run 7 — 37 net-new, AUG/JUL-2022 WINDOW)

**Result: 37 net-new (49 raw → 12 junk cleaned, IDs 282224727–282224817)**. AUG-2022 + JUL-2022 windows mined via 14 targeted terms → 170 repos processed (sorted by stars desc). 2022 windows STILL productive (no exhaustion signal yet — 149→170 repos). **Junk cleaned (12):** `Leb Team` (@xauat.edu.cn team email), `Info Tusarahamed` (`info.` prefix), `Intelligent Gp` ("Gp"), `Dariansteyn Design` ("Design"), `Deepakkurmi Emoment` (company domain), `Too Margin`, `Stramaz Com` ("Com"), `Ch Ng` (fragments), `Coder Deepakyt` ("Coder"), `Tershixia Hwc`, `Solitarior Torre` (handle), `Noah Tran` (name/email mismatch vs orientsoftware.com). **Names fixed (3):** `Sandro Hme`→`Sandro Boehme`, `Thibault Kaz`→`Thibault Henry`, `Krzysztof Ts`→`Krzysztof Wasylow` (non-ASCII/author-suffix fragments). **New filters added to v4.py:** SKIP_FIRST_NAMES += info/coder/intelligent/dariansteyn/deepakkurmi/too/stramaz/tershixia/solitarior/leb/ch; SKIP_LAST_NAMES += team/gp/design/emoment/margin/com/hwc/torre. **Next windows:** JUN-2022 + MAY-2022.

### Tier 100 (Aug 31, 2026 cron Run 6 — 32 prospects, OCT/SEP-2022 WINDOW)

**Result: 32 net-new (37 raw → 32 after cleanup, IDs 282222887–282222948)**. OCT-2022 + SEP-2022 windows mined via 14 targeted terms → 149 forex repos processed (sorted by stars desc). **Cleanup (5 junk removed):** `Pinscher Ninja` (handle-derived from `pinscher.ninja89@gmail.com`), `Yin Freeman` (`tankthepump@protonmail.com` — handle email, name from profile), `Andrei Kuminov` (@iondv.com), `Naruedol Yoojun` (@seagate.com), `Don Carlos` (@eztechmedia.com) — 3 corporate employee emails. Also fixed `Benoit Indep` → `Benoit Durand` (the `indep` suffix got picked as last name). **New filters:** `ninja`/`pinscher` → SKIP_LAST_NAMES; `@seagate.com`/`@iondv.com`/`@eztechmedia.com` → JUNK_EMAIL_PATTERNS. 2022 windows still productive (149 repos, no exhaustion signal). **Next windows:** AUG-2022 + JUL-2022.

### Tier 99 (Aug 31, 2026 cron Run 4 — 41 prospects, FEB/JAN-2023 WINDOW)

**Result: 41 net-new prospects (IDs ~282003184–282003257)**. FEB-2023 + JAN-2023 windows mined via 14 targeted terms → 180 repos processed (sorted by stars desc). Windows still productive despite "thinning" warning from Run 3 — 41 net-new is the best single-run yield since the MAR-JUN 2024 targeted-terms breakthrough. **Post-run cleanup:** 5 junk records removed (Trinity Crypto=handle, Plusgenie Ltd=company, Kd Kd=duplicate-handle, Lokesh Beyondx=handle, Udo Ller=develop@ prefix). **New finding:** corporate work emails still slip through (@1mg.com, @lcwaikiki.com, @veridexaholding.com, @streamlit.io, @bulb.co.uk) — these are employee commits in tradingview repos, not individual traders. Consider extending JUNK_EMAIL_PATTERNS to block more corporate TLDs (but keep @microsoft/@outlook/@hotmail/@live/@gmail valid). **Next windows:** DEC-2022 + NOV-2022.

### Tier 98 (Aug 31, 2026 cron — 20 prospects, AUG/JUL-2023 WINDOW)

**Result: 20 net-new prospects (IDs 281432794–281432945)**. AUG/JUL-2023 windows mined via 14 targeted terms → 202 forex repos → 180 processed (sorted by stars desc). **Quality finding:** "Im Business" (ID 281432897) — `im.kuro.business@gmail.com` split → first="Business" (handle-adopted-as-name). Added `business` to `SKIP_FIRST_NAMES`. **Domain finding:** `@microsoft.com`/`@hotmail.com`/`@outlook.com`/`@live.com` are VALID personal domains — Microsoft employees use personal corp emails on GitHub. Do NOT add to JUNK_EMAIL_PATTERNS. **Next windows:** JUN-2023 + MAY-2023.

### Tier 97 (Aug 27, 2026 cron #8, ~21:30 UTC — 9 prospects, AUG-2025 WINDOW)

**Result: 9 net-new prospects (IDs 271029321–271029329)**, 1 dup (Kamran Ali id 234963877). **AUG 2025 WINDOW MINED** via `created:2025-08-01..2025-08-31`. 7 terms → totals: forex 716 / mt5 187 / xauusd 53 / mql5 59 / scalper 113 / xau 116 / metatrader 65. Cloned 80 repos (depth 1, 0 CLONE_FAIL) → 56 personal emails → 20 with real first+last → 10 unique new → 9 net-new (1 dup).

**Aug 2025 trends:** More `forex-backtester` Python repos (MIT-licensed, individual devs) vs Sep's EA-heavy mix. Strong `xauusd-*` mobile-app/analysis repos (Indonesian/Thai devs) — `xau` term most productive. Personal-domain TLDs (`.lt`/`.cz`/`.eu`/`.ac.in`) = 4x higher real-trader confidence than gmail/yahoo.

**Quality winners (NEW patterns):**
- **Personal-domain TLD (high signal)**: `remigijus@jarmalavicius.lt`, `remind@remind.cz`, `nathan.donadey@epitech.eu`, `chiragkumar.patel@iitgn.ac.in`
- **Email = firstname.lastname pattern** (Aug's highest-quality signal): `nathan.donadey@`, `chiragkumar.patel@`, `jagaa_tsg@yahoo.com`, `atilaahmet07@`
- **Brand-handle + real-email-authoritative**: `enguunfunded` git + `jagaa_tsg@yahoo.com` → "Jagaa Tsg"
- **Indonesian/Thai .com accounts** in XAUUSD mobile-app repos
- **Single-name+lastname-from-initial-handle**: `work.dvivek@gmail.com` + `dvivek9` → "Work Dvivek"
- **Git-handle-as-real-name**: `KamranAliOfficial` → "Kamran Ali" (deduped with Tier 96)

**Yield:** 80 cloned → 56 personal emails (70%) → 20 first+last (25%) → 9 net-new (11%). Lower than Tier 96's 43% clone→prospect.

**Next untapped:** JUL 2025 via `created:2025-07-01..2025-07-31` (7 fresh monthly windows remain: Jul/Jun/May/Apr/Mar/Feb/Jan 2025).

**NOTE:** `people.people.created_date` is NOT auto-populated — must be set explicitly or back-filled with `UPDATE ... SET created_date = NOW() WHERE created_date IS NULL AND source = 'forex-scout'`.

---

### Tier 96 (Aug 27, 2026 cron #7, ~19:30 UTC — 34 prospects, SEP-2025 WINDOW)

**Result: 34 net-new prospects (IDs 270514909–270514942)**, 1 sibling-dupe (Yash Verma, id 248782626). **SEP 2025 WINDOW MINED** via `created:2025-09-01..2025-09-30`. 7 terms → totals: forex 563 / mt5 176 / xauusd 46 / scalper 86 / mql5 69 / metatrader 88 / xau 82. Cloned 80 repos → ~50 personal emails → 35 clean → 34 net-new (**~43% clone→prospect, best yield in days**).

**Productive Sep terms:** `forex`/`mt5`/`xauusd`/`mql5`/`scalper`/`xau`. `xau` much richer in Sep than Mar/Apr (less `robotfx` brand-farm saturation).

**Name patterns (NEW):**
- **handle-as-first + email-as-surname**: `kwakughartey1@` → Kwaku Ghartey (Ghanaian)
- **email-authoritative first.last**: `s.s.rajesh20@` → S. Rajesh
- **drop-"new"-from-handle**: `salman_new_asus` + `salman.soltaniyan` → Salman Soltaniyan
- **handle-as-both-name-parts**: `Njhcg17 Kim`, `Ding 9736`
- **brand-handle + real-email-authoritative**: `Machofxgh` + `kwakughartey1@gmail.com` → Kwaku Ghartey
- **Persian/Polish/Korean**: `soheilhesar@`, `rdsks1000@`, `mark929@aniss.kr`
- **Chinese `163.com` real-provider**: `fhcy886@163.com` (NOT a QQ burner)
- **anonymized git + profile-name-fallback**: `thelaziestcat` + `rleydev` → Riley Dev
- **handle-as-forex-brand + first-name-only-surname**: `Morning-Star213` + `artem.sokolovsky.888@` → Artem Sokolovsky

**Skips:** Noreply-only AI-agent commits, brand/company emails, repo-not-forex, burner/fake-domain, `*-cmd` AI-handle, `ischhfd83@rambler.ru` farm (NOT in Sep 2025).

**Next untapped: AUG 2025** (8 fresh windows: Aug/Jul/Jun/.../Jan 2025).

---

### Tier 95 (Aug 27, 2026 cron #6, ~16:30 UTC — 34 prospects, OCT-2025 WINDOW)
34 net-new. OCT 2025 mined via `created:2025-10-01..2025-10-31`. 7 terms. Cloned 80 → 35 net-new. Second-best yield day.

### Tier 94 (Aug 27, 2026 cron #5, ~15:00 UTC — 15 prospects, NOV-2025 WINDOW)
15 net-new. NOV 2025 mined. Lower yield — more institutional repo noise.

### Tier 93 (Aug 27, 2026 cron #4, ~13:30 UTC — 14 prospects, DEC-2025 WINDOW)
14 net-new. DEC 2025 mined.

### Tier 92 (Aug 27, 2026 cron #3, ~11:30 UTC — 31 prospects, JAN-2026 WINDOW)
31 net-new. JAN 2026 mined.

### Tier 91 (Aug 27, 2026 cron #2, ~09:47 UTC — 25 prospects, FEB-2026 WINDOW)
25 net-new. FEB 2026 mined.

### Tier 90 (Aug 27, 2026 cron — 30 prospects, MAR-2026 WINDOW)
30 net-new. MAR 2026 mined. First run of the day.

### Tier 88 (Aug 26, 2026 cron, ~13:35 UTC — 21 prospects, APR-2026 WINDOW)
21 net-new. APR 2026 mined.

### Tier 87 (Aug 26, 2026 cron, ~11:35 UTC — 15 prospects, MAY-2026 WINDOW)
15 net-new. MAY 2026 mined.

### Tier 86 (Aug 26, 2026 cron, ~09:25 UTC — 8 prospects, today-only window)
8 net-new. Today-only `created:>` window.

### Tier 85 (Aug 26, 2026 cron, ~07:22 UTC — 19 prospects, JUN-GAP + TODAY dual-window)
19 net-new. JUN 2025 gap-fill + today.

### Tier 84 (Aug 25, 2026 cron #7, ~03:30 UTC — 8 prospects, YOUTUBE PIVOT)
8 net-new via YouTube comment scraping (pivot from saturated GitHub).

### Tier 83 (Aug 25, 2026 cron #6, ~21:00 UTC — 15 prospects) — 15 net-new
### Tier 82 (Aug 25, 2026 cron #5, ~19:20 UTC — 32 prospects) — 32 net-new
### Tier 81 (Aug 25, 2026 cron #4, ~17:25 UTC — 12 prospects) — 12 net-new
### Tier 80 (Aug 25, 2026 cron #3, ~15:29 UTC — 20 prospects) — 20 net-new
### Tier 77 (Aug 24, 2026 cron #9) — 13 net-new
### Tier 76 (Aug 24, 2026 cron #8) — 7 net-new + 1 enrichment
### Tier 75 (Aug 24, 2026 cron #7) — 10 net-new
### Tier 74 (Aug 24, 2026 cron #6) — 9 net-new
### Tier 73 (Aug 24, 2026 cron #5) — 11 net-new
### Tier 72 (Aug 24, 2026 cron #4) — 4 net-new
### Tier 71 (Aug 24, 2026 cron #3) — 7 net-new
### Tier 70 (Aug 24, 2026 cron #2) — 10 net-new
### Tier 69 (Aug 24, 2026 cron — 26 prospects, first run since Aug 22) — 26 net-new
### Tier 68 (Aug 22, 2026 cron #3, ~17:25 UTC) — 13 net-new
### Tier 67 (Aug 22, 2026 cron #2, ~15:21 UTC) — 10 net-new
### Tier 66 (Aug 22, 2026 cron #1, ~09:45 UTC) — 9 net-new
### Tier 65 (Aug 21, 2026 cron #5, ~15:38 UTC) — 8 net-new
### Tier 63 (Aug 21, 2026 cron #3, ~12:39 UTC) — 11 net-new
### Tier 62 (Aug 21, 2026 cron #2, ~09:52 UTC) — 7 net-new
### Tier 61 (Aug 21, 2026 cron #1, ~07:48 UTC) — 10 net-new
### Tier 60 (Aug 20, 2026 cron #3) — 7 net-new
### Tier 57 (Aug 19, 2026 cron #4) — 6 net-new
### Tier 56 (Aug 19, 2026 cron #3) — 11 net-new
### Tier 55 (Aug 19, 2026 cron #2) — 8 net-new
### Tier 54 (Aug 19, 2026 cron — 15 prospects, best yield in recent cycles) — 15 net-new
### Tier 53 (Aug 18, 2026 cron) — 7 net-new
### Tier 51 (Aug 17, 2026 cron #2) — 6 net-new
### Tier 48 (Aug 14, 2026 cron — 9 prospects, SECOND bare-term batch unlocked most new repos) — 9 net-new
### Tier 49 (Aug 14, 2026 cron #2, ~17:21 UTC) — 5 net-new
### Tier 39 (Aug 13, 2026 cron #4 — GitHub REVIVED via BROAD single-word queries) — GitHub REVIVED after saturation

---

## See Also

- **forex-scout** (main SKILL.md) — current workflow, source priority, query variants, DB insertion pattern, deduplication.
- **references/devto-tier-history.md** (separate file) — full dev.to tier history Tiers 1–23.
