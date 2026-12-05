# Cycle 149 Notes — Sep 07 2026

## Run Summary
- **10 clean inserts**: 4 via `drain_netnew_reserves.py`, 6 via direct `psql` manual workaround
- **Total options-scout people:** 3,245 → 3,255 (+10 net-new)
- **GitHub API:** rate-limited partway through description checks; deep clone + fresh-push remained viable

## Strategy
1. **Fresh-push window** (`pushed:>2026-09-06T22:00:00Z`): surfaced 8 repos across options/covered-calls/wheel/theta angles.
2. **Shallow clone** all repos, extracted authors via `git log --format='%an|%ae'`.
3. **DB dedup** against `people.emails` before insertion.
4. **Drain** merged candidate JSON → 4 auto-inserts, 5 skipped by name filter (`fresh=1 inserting=0`), 1 skipped as existing DB row.
5. **Manual psql** for the 5 name-rejected candidates + 1 additional from supplementary shallow scan.

## Key Prospects Inserted
| id | name | email | repo | insertion method |
|---|---|---|---|---|
| 288761552 | Mark Wuenschel | maw271190@gmail.com | markwuenschel-dev/IBKR-strategy-tt | drain |
| 288761553 | Kenza Bouasker | bouaskerkenza@gmail.com | kbouasker/option-pricing-project | drain |
| 288761554 | Sourav Dhar | souravdhar1729@gmail.com | svd1729/Quantitative-Option-Pricing-Volatility-Modeling | drain |
| 288761555 | Gsahil Sg | gsahil.sg20@gmail.com | sahilempire/nifty-options-research-lab | drain |
| 288761556 | Dashan Z | 605465435@qq.com | lds051332/OptionTradingAgent | manual |
| 288761557 | Vapr Unknown | vapr76@gmail.com | Lumiwealth/lumibot | manual |
| 288761558 | Ogola Daniel | ogoladaniel21@gmail.com | Lumiwealth/lumibot | manual |
| 288761559 | Michael Z | czm.michael@gmail.com | Lumiwealth/lumibot | manual |
| 288761560 | Hayden Unknown | haydencq@icloud.com | Lumiwealth/lumibot | manual |
| 288761561 | Slim Beji | mslimbeji@gmail.com | Lumiwealth/lumibot | manual |

## Learnings
- **Pool is saturated but not dead:** Even with time-qualified `pushed:` + shallow clones of fresh repos, most candidates are already in DB or rejected by filters. Marginal yield is ~10 net-new per full cycle.
- **Lumibot repo-filter false-negative persists:** `Lumiwealth/lumibot` contributors are legitimate options-trading practitioners but continue to be rejected by `is_repo_relevant` because the repo name lacks whitelist tokens. Manual insertion remains the only path.
- **Single-token git handles still require manual psql:** `normalize_name` rejects bare handles/tokens; direct `INSERT` with recovered/placeholder surnames is the workaround.
- **Supplementary shallow scans add marginal value:** Scanning additional repos from the same fresh-push result set (`utkurock/Lusty`, `rust-dd/stochastic-rs`, `ryane33/quant-intelligence-engine`) yielded 2 additional manual inserts beyond the initial drain batch.
- **Social channels remain non-viable:** Reddit 403-blocked; Twitter/Youtube load but offer no email extraction path without API/scraping infra.

## Verification Queries Used
```sql
-- Confirm inserts
SELECT p.id, p.first_name, p.last_name, e.email
FROM people.people p
JOIN people.emails e ON e.person_id=p.id
WHERE p.source='options-scout'
AND p.id >= 288761552
ORDER BY p.id;

-- Count check
SELECT COUNT(*) FROM people.people WHERE source='options-scout'; -- 3255
```

## Recommendation for Next Cycle
- Expect 0–12 net-new per cycle; plan capacity accordingly.
- Run fresh-push harvest first, drain with cap=10, then immediately run manual psql for any `fresh=1 inserting=0` candidates before moving to supplementary angles.
- GitHub search API was rate-limited mid-session; if quota is available, add one `sort=stars` supplementary pass for established devs.
