# Cycle 99 — Aug 28, 2026 (GitHub Deep Harvest Post-YouTube Quota)

## Yield

- **7 clean net-new** legitimate options-trading prospects (21 raw inserted, 14 false-positives invalidated post-review)
- DB: 2158 → 2179 people (options-scout)
- Emails: 2185 → 2204
- IDs inserted: 271238930–271239028 (21 total)
- IDs invalidated: 271238933–271238944, 271239023, 271239026 (14 total)

## Method

1. **YouTube API v3 quota EXHAUSTED** (429 RESOURCE_EXHAUSTED, consumer project 478323558736, 100 units/day `search.list` quota). Cycle 97 sweep earlier today burned through it. Pivoted to GitHub deep harvest as fallback (cycle 98 pattern).

2. **Fresh GitHub harvest** — 9 search angles:
   - 7 fresh-repo searches (`created:>2026-08-25`): low yield (1-3 repos each, many rate-limited)
   - `option chain api` pages 9-12 (cycle 98 mined p1-8): 48 repos
   - `awesome-quant` re-mine (accrues contributors — cycle 34): 12 repos
   - **Total: 57 repos scanned, 97 candidates in netnew.json**

3. **Multi-pass drain** (patched drain script with word-boundary whitelist fix + BAD_NAME_TOKENS additions):
   - Pass 1 (cap=15): raw=97 fresh=58 inserting=15 → 15 inserted
   - Pass 2 (cap=15): raw=97 fresh=39 inserting=6 → 6 inserted
   - Pass 3 dry-run (cap=0): raw=97 fresh=33 inserting=0 → exhausted (all SKIP'd by name normalization)

4. **Post-review cleanup** — 14 false-positives caught:
   - 12 from `veorq/awesome-post-quantum` (post-quantum cryptography, NOT options — "quant" matched inside "quantum")
   - 1 from `jeffreylanters/unity-nest-utilities-client` (NestJS utilities, not options)
   - 1 from `ishandutta2007/Awesome-Quantum-Machine-Learning` (quantum ML, "quantum" matched "quant")
   - Invalidated via `UPDATE people.people SET status='invalid'` + `UPDATE people.emails SET validation_status='invalid'`

## Net New Clean Prospects (7)

| Name | Email | Repo | Notes |
|------|-------|------|-------|
| Michael Chu | mchchu88@gmail.com | 2045matrix/optix | Interactive 3D options surface visualizer ("Transform options surface") |
| Dan Chrostowski | dan@danchrostowski.com | dchrostowski/investopedia_simulator_api | Investopedia stock simulator API (4 secondary emails merged) |
| Huy Tran | httran8884@gmail.com | alexgolec/tda-api | TD Ameritrade API client for Python |
| Ernie Chang | ernie.chang@kronosresearch.com | ernie55ernie/awesome-quant | awesome-quant contributor, Kronos Research (quant trading firm) |
| Cse Ztliang | cse.ztliang22@gzu.edu.cn | Serennity007/awesome-stock-quant-skills | Student (Guangzhou University), stock quant skills |
| Michal Perni | michal.perni11@gmail.com | wilsonfreitas/awesome-quant | awesome-quant contributor |
| Miro Eden | miro.eden82@gmail.com | wilsonfreitas/awesome-quant | awesome-quant contributor |

## Critical Fixes Applied (Cycle 99)

### P1: Word-boundary whitelist matching in `is_repo_relevant` (replaces substring matching)
**Root cause:** Bare `"quant"` in whitelist matched inside `"quantum"` → flooded 12 cryptography researchers from `veorq/awesome-post-quantum`. Also `"option"` matched inside `"optional"` (JS optional-chaining repos).  
**Fix:** Replaced `any(w in combined for w in whitelist)` with regex word-boundary patterns:
```python
_patterns = [re.compile(r'\b' + re.escape(w) + r'\b') for w in whitelist]
if any(p.search(combined) for p in _patterns):
```
**Precedent:** Cycle 94 removed bare `"goog"` (matched "google/googlecloud"). Now all short tokens use word boundaries.

### P2: BAD_NAME_TOKENS additions (cycle 98 P2 fix applied)
Added handle-artifact surname tokens: `chatgpt`, `funda`, `gamesrindia`, `miou`, `corporate`, `steam`.

### P3: Description-passing bug fixed in drain script
Fixed stale `c.get("description")` scope bug — description now properly passed per-candidate through the tuple `(name, email, repo, stars, canon, desc)`.

## Remaining Candidates (All SKIP'd by Name Normalization)

33 fresh candidates remain in netnew.json, all SKIP'd by `normalize_name`:
- Single-token handles (`rishipani`, `sahadeb`, `brycx`, `amitesh-m`, etc.)
- Handle-artifact names with digits (`gaurav23v`, `hedge0`, `weilintuye95`, `pengpengyi92`, etc.)
- Initials-only (`P S Solanki`, `M. Gholamzadeh`)
- CamelCase handles without email recovery (`FrankLin`, `letzzBuild`, `saurabh.xyz`, `binarynightowl`)
- `"Work"` suffix blocked (`Seanadams Work`)

**All perfect-name legitimate candidates (Meghana Sancheti, Hirak Jyoti Kalita, Sarmen Sinanian, Alex Golec, David Andreoletti, Leandro Vallejos, Anurag Roy, Hamza El Achouri, Thomas St. Yeng, Prajwal Ramakrishna) were ALREADY IN DB from prior cycles.**

## Next Cycle Recommendations

1. **YouTube quota resets ~midnight PT** — re-run cycle 97 video-description sweep with rotated terms (`monthly options income` / `option selling tutorial` / `premium selling strategy` / `naked put selling` / `iron condor income`).

2. **GitHub deep harvest** — continue `option chain api` p13+ (cycle 99 went to p12). Also `implied volatility surface` p6+, `vega greeks options` p7+, `options greeks` p6+.

3. **awesome-quant re-mine** — continues to accrue contributors (Ernie Chang, Michal Perni, Miro Eden from this cycle).

4. **Name recovery improvements** — many legit options-trading candidates (Diagonal-Spread-Options-Scanner, option-chain-algotrade, OptionsTradingGui, etc.) are SKIP'd by single-token handles or digits in name. Consider manual curation pass or enhanced email-local-part recovery for these.

5. **YouTube quota increase request** — file GCP quota increase for project 478323558736 (current 100 units/day on `search.list` is the hard bottleneck).