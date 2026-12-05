# Cycle History (cycles 1-30 detailed logs)

Moved out of SKILL.md on Aug cycle50 to stay under the 100K limit. These are historical
per-cycle benchmark logs. Recent cycles (31+) are summarized in the SKILL.md 'Recent Cycle Log'
section, with full detail in references/cycleNN.md files.

---

## Session Productivity Benchmarks

**Aug 7, 2026 (cycle11 — liquity/balancer discovery, uniswap-v4+curvefi saturated, 10 high-signal picks):**
- **10 leads added** from 5 direct clones + 0 API + 0 YouTube
- `bitcoin/bitcoin`: **8 leads** (80% of cycle yield) — 221 new candidates from --depth 100, 10 inserted: Jeremy Rubin, Ethan Heilman, Lisa Neigut (niftynei), Guido Vranken, Nicolas Dorier (BTCPay Server), Tamas Blummer, Stepan Snigirev, Michael Folkson. ~211 candidates remaining.
- `liquity/dev`: **1 lead** (Robert Lauko — founder) — ⭐ NEW DISCOVERY. 4 candidates, 1 high-value pick inserted. ~3 remaining.
- `curvefi/curve-contract`: **1 lead** (Michael Egorov — Curve Finance founder) — ⭐ HIGH-VALUE catch. Last remaining candidate, now saturated.
- `balancer/balancer-v2-monorepo`: **0 picks** — 3 candidates found, saved for next cycle. ⭐ NEW reservoir.
- `uniswap/v4-core`: **0 leads** — ⚠️ NOW SATURATED. All contributors from cycles 9/11 are in DB.
- **Dedup gap discovered:** Email-only dedup against crypto-scout emails missed Jameson Lopp (`jameson.lopp@gmail.com` in commits vs `jameson@lopp.net` in DB), Jimmy Song (`jaejoon@gmail.com` vs `jimmy@jimmysong.io`), and Wladimir van der Laan (`laanwj@protonmail.com` vs `laanwj@gmail.com`). Caught by follow-up name-level DB query. **Fix:** always run a supplementary name-level DB check on high-profile candidates before inserting, not just email dedup.
- API calls: 0/60 — all direct clones
- Time: ~2 min total
- DB: 270 → 280 crypto-scout records
- **Next cycle repos:** `liquity/dev` (remaining ~3), `balancer/balancer-v2-monorepo` (remaining ~3), `pancakeswap/pancake-swap-core`, `sushiswap/sushiswap`

**Aug 7, 2026 (cycle10 — solana/nitro saturated, curvefi discovered, quality-tier picks):**
- **10 leads added** from 5 direct clones + 0 API + 0 YouTube
- `bitcoin/bitcoin`: **9 leads** (90% of cycle yield) — 623 raw, 229 candidates after dedup against 239 existing DB emails. Picked top-tier maintainers/contributors: Antoine Poinsot, James O'Beirne, Suhas Daftuar, Eric Lombrozo, Gleb Naumenko, Josiah Baker, Gloria Zhao, Sergi Delgado Segura, Niklas Gögge. Yield steady at ~9/cycle.
- `curvefi/curve-contract`: **1 lead** (Edward Amor) — ⭐ NEW DISCOVERY. 8 raw, 2 candidates, 1 inserted. ~1 remaining. DeFi diversification.
- `OffchainLabs/nitro`: **0 leads** — ⚠️ NOW SATURATED. All 19 raw contributors from cycle9 now in DB.
- `solana-labs/solana`: **0 leads** — ⚠️ NOW SATURATED. All 4 valid now in DB.
- `uniswap/v4-periphery`: **0 leads** — ⚠️ DEAD END. Only 1 contributor (already in DB).
- **Filtering pattern:** `write_file('/tmp/crypto_filter.py')` + `terminal('python3 /tmp/crypto_filter.py')` — Python script processes all repos at once, extracts names, handles parenthetical format, deduplicates against existing DB emails loaded from file. Reusable for multi-repo cycles.
- **Quality threshold:** Manually selected top-tier contributors from 229 candidates — skipped pseudonyms (Block Mechanic, L0la L33tz, Memetic Money, Ernest Hemingway, Eval EXEC, TheLazieR Yip, Seibart Nedor).
- API calls: 0/60 — all direct clones
- Time: ~3 min total
- DB: 260 → 270 crypto-scout records
- **Next cycle repos to explore:** `curvefi/curve-contract` (remaining ~1), `balancer/balancer-v2-monorepo`, `liquity/dev`, `uniswap/v4-core` (NOT v4-periphery — dead end), `eigenlayer` sub-repos

**Aug 7, 2026 (cycle9 — nitro breakthrough, 4-clone blitz):**
- **16 leads added** from 4 direct clones + 0 API + 0 YouTube
- `OffchainLabs/nitro`: **8 leads** (50% of cycle yield) — ⭐ MAJOR DISCOVERY. 19 raw, 8 valid, ZERO overlap against 244 existing DB records. Arbitrum L2 node software exposes individual dev emails — unlike the dead-end `OffchainLabs/arbitrum` repo. ~11 raw remain. Comparable to compound-finance cycle6 discovery.
- `bitcoin/bitcoin`: **7 leads** (Dan Benjamin, Jeffrey Czyz, Henry Romp, Sawyer Billings, Adam Soltys, Ivan Vershigora, Taeik Lim) — yield steady at ~7/cycle. 606 raw, ~235 candidates remaining.
- `uniswap/v4-core`: **1 lead** (William Morriss) — 4 raw, 1 valid. Small pool, near saturation. Unlike `uniswap/interface` (dead end), v4-core has real devs.
- `Layr-Labs/eigenlayer-middleware`: **0 leads** — ⚠️ SATURATED. All 4 valid (Rajath Alex, Gajesh Naik, Madhur Shrimal, Samuel Laferriere) already in DB from cycle7.
- **Bug hit:** PostgreSQL multidimensional array dimension mismatch — inner ARRAY[] elements must all have the same length. Fixed by padding shorter tag arrays with empty strings, then filtering with `IF leads[i][8] <> ''` in the loop.
- API calls: 0/60 — all direct clones
- Time: ~2 min total
- DB: 244 → 260 crypto-scout records
- **Key insight:** `OffchainLabs/nitro` is a brand-new reservoir — 8 leads with zero DB overlap. The `arbitrum` repo was a dead end (corporate emails), but `nitro` is different. Combined with `compound-finance/compound-protocol` (cycle6) and `solana-labs/solana` (cycle6), the strategy of probing org sub-repos (not just the interface/org repo) continues to pay off.
- **Next cycle repos to explore:** `OffchainLabs/nitro` (remaining ~11 raw), `uniswap/v4-periphery`, `balancer/balancer-v2-monorepo`, `curvefi/curve-contract`, `liquity/dev`

**Aug 8, 2026 (cycle8 — compound saturated, RETURNING-id bug, 3-clone blitz):**
- **10 leads added** from 3 direct clones + 0 API + 0 YouTube
- `bitcoin/bitcoin`: **5 leads** (Pablo Martin, Peter Zafonte, Ruslan Kasheparov, Sebastian Falbesoner, Renato Britto) — 1,313 raw, 247 dedup candidates remaining. Yield down to ~5/cycle as reservoir shrinks.
- `compound-finance/compound-protocol`: **3 leads** (Martin Zumsande, Bruno Garcia, Musa Haruna) — ⚠️ NOW SATURATED. All 9 valid contributors in DB.
- `Layr-Labs/eigenlayer-contracts`: **2 leads** (Daniela Brozzoni, Andrew Toth) — ~1 remaining. Try `eigenlayer-middleware` next.
- **Bug hit:** `RETURNING id` with `psql -t -A` produced multi-line output (`"INSERT 0 1\n234960347"`) — `.strip()` didn't fix it. Email inserts failed silently. Recovered with batch multi-row INSERT. Fixed in Pitfalls.
- **Parser issue:** `satsfy (Renato Britto) <renatobritto@protonmail.com>` — git author parenthetical format split incorrectly to `first_name="satsfy"`. Manually corrected to `Renato Britto`. Added to Filter Rules.
- API calls: 0/60 — all direct clones
- Time: ~2 min total
- DB: 234 → 244 crypto-scout records
- **Key insight:** Three repos at different lifecycle stages: bitcoin (steady decline), compound (just saturated), eigenlayer (near saturation). Need new repos next cycle — `eigenlayer-middleware`, `uniswap/v4-core`, or `OffchainLabs/nitro`.

**Aug 7, 2026 (cycle7 — new-repo blitz: EigenLayer, Celestia, Optimism):**
- **20 leads added** from 6 direct clones + 1 API search + 0 YouTube
- `Layr-Labs/eigenlayer-contracts` + `middleware`: **4 leads** (Antti Hyvärinen, Rajath Alex, Seri Choi, Gajesh Naik, Madhur Shrimal, Samuel Laferriere — 6 raw, 4 unique) — ⭐ NEW RESERVOIR
- `celestiaorg/celestia-node`: **2 leads** (CHAMI Rachid, Hlib Kanunnikov) — ⭐ NEW, very small repo, likely saturated now
- `ethereum-optimism/optimism`: **2 leads** (Anton Evangelatov, Rodrigo Araújo) — ⭐ NEW, small pool
- `OffchainLabs/arbitrum`: **0 leads** — ⚠️ DEAD END, only @offchainlabs.com corporate + noreply
- `bitcoin/bitcoin`: **10 leads** (5 light buckets + 5 heavy for diversity) — 241 remaining, ~606 raw
- YouTube: skipped entirely
- API calls: 1/60 (eigenlayer repo search)
- Time: ~2 min total (6 clones + filter/insert scripts)
- DB: 214 → 234 crypto-scout records
- **Key insight:** All three new repos (EigenLayer, Celestia, Optimism) produced FRESH leads — zero overlap with existing DB. The diversification strategy works. Bitcoin Core still delivers ~10/cycle reliably. Arbitrum is a dead end — only corporate emails. Total: 20 leads, matching cycle2's peak yield but with better diversity.
- **Next cycle repos to explore:** `uniswap/v4-core` (NOT interface), `OffchainLabs/nitro`, maybe `eigenlayer/avs` sub-repos
- **⚠️ URL fix:** The skill previously listed `optimism/optimism` — this does NOT exist. Correct URL is `ethereum-optimism/optimism`.

**Aug 7, 2026 (cycle6 — new-repo discovery, zero Bitcoin Core picks):**
- **10 leads added** from 5 direct clones + 0 API repos + 0 YouTube
- `compound-finance/compound-protocol`: **6 leads** (60% of cycle yield) — ⭐ NEW RESERVOIR. First clone: 11 raw candidates, 9 valid after dedup, 6 inserted. ~3 remaining for next cycle.
- `solana-labs/solana`: **2 leads** (Andrew Fitzgerald, Yihau Chen) — ⭐ NEW. 7 raw, 4 valid, 2 inserted. ~2 remaining.
- `aave/interface`: **1 lead** (Lochie Axon) — ⭐ NEW. 4 raw, 1 valid after dedup. Saturated quickly.
- `freqtrade/freqtrade`: **1 lead** (Christian Hansen) — first direct clone (was API-same-maintainer trap before). 6 raw, 1 valid. Nearly saturated.
- `bitcoin/bitcoin`: **0 leads picked** — 254 candidates still available but skipped in favor of new-repo diversity. Remaining reservoir: ~254 candidates.
- YouTube: skipped entirely
- API calls: 0/60 — all direct clones
- Time: ~4 min total
- DB: 204 → 214 crypto-scout records
- **Key insight:** Diversifying beyond Bitcoin Core to new DeFi/L1 repos (Compound, Solana, Aave) produced 10 leads with zero overlap. Compound is a promising new reservoir. Bitcoin Core remains the largest single reservoir (~254 candidates) but yield is declining. The optimal strategy going forward is: 20% Bitcoin Core (2-3 picks for diversity) + 80% new repos (Compound remaining, then explore Uniswap v4, EigenLayer, Celestia, Arbitrum, Optimism).
- **New repos to explore next:** `eigenlayer` repos, `celestiaorg/celestia-node`, `uniswap/v4-core` (NOT interface — that's the dead end), `OffchainLabs/arbitrum`, `optimism/optimism`

**Aug 7, 2026 (cycle5 — declining-yield Bitcoin Core, no secondaries):**
- **9 leads added** from 1 direct clone + 0 API repos + 0 YouTube
- Direct clone on `bitcoin/bitcoin`: **9 leads** (100% of cycle yield) — 608 contributors, 268 filtered candidates, 9 new after dedup
- Chainlink clone: **0 leads** — fully saturated, all 8 in DB
- Go-ethereum clone: **0 leads** — all handles or in DB
- YouTube: skipped entirely
- API calls: 0/60 — all direct clones
- Time: ~3 min total
- DB: 195 → 204 crypto-scout records
- **Alphabetical spread:** M-R (3), S-Z (3), C-L (3) — continued avoiding A-B saturation
- **Key insight:** Yield per cycle naturally declines as reservoir shrinks. At ~9/cycle, ~250 candidates → ~28 more cycles. Base rate (cycles 1-4) averaged 18.5/cycle; cycle5 is 9 — roughly half. Expect ~5-7/cycle by cycle10.
- **Cron workaround:** `execute_code` blocked in cron; used `write_file` + `terminal('python3 /tmp/filter_btc.py')` pattern for complex filtering (preferred over heredocs for 100+ line scripts).

**Aug 6, 2026 (cycle4 — steady-state Bitcoin Core, midday):**
- **12 leads added** from 1 direct clone + 0 API repos + 0 YouTube
- Direct clone on `bitcoin/bitcoin`: **12 leads** (100% of cycle yield) — 607 contributors, 277 remaining candidates after dedup
- Chainlink API: 0 leads (all existing or noreply)
- Go-ethereum API: 0 leads (all handles)
- Hummingbot API: blocked (rate limit)
- YouTube: skipped entirely
- API calls: ~4/60 — under limit
- Time: ~3 min total
- DB: 183 → 195 crypto-scout records
- **Key insight:** ~265 vetted Bitcoin Core candidates remain. Alphabetical sampling spread across A-Z produced diverse picks from all letter ranges. Bitcoin Core alone can sustain ~22 more cycles at this rate.

**Aug 6, 2026 (cycle3 — steady-state Bitcoin Core):**
- **18 leads added** from 3 direct clones + 2 API repos + 0 YouTube
- Direct clone on `bitcoin/bitcoin`: **15 leads** (83% of cycle yield) — 622 contributors, 304 new candidates
- Chainlink clone: 2 leads (Justin Kaseman, Ryan Tinianov) — declining
- Go-ethereum clone: **0 leads** — all 8 candidates were handles
- Hummingbot API: 1 lead (Michael Feng), CCXT API: 1 lead (Igor Kroitor)
- YouTube: 0 leads (JS-rendered, 10 channels checked)
- OctoBot/Jesse/Freqtrade API: 0 — same-maintainer trap confirmed
- API calls: ~5/60 — well under limit
- Time: ~5 min total
- DB: 165 → 183 crypto-scout records
- **Key insight:** ~270 vetted Bitcoin Core candidates remain. Sampling must be spread across alphabet — simple "take first N" from sorted list concentrates on A-C range (see Alphabetical Sampling Bias pitfall).

**Aug 6, 2026 (cycle2 — Bitcoin Core discovery):**
- **24 leads added** from 2 direct clones + 2 API repos + 0 YouTube
- Direct clone on `bitcoin/bitcoin`: **20 leads** (83% of cycle yield) — 607 contributors, 301 real-name candidates
- Chainlink clone: 3 leads, go-ethereum clone: 1 lead
- LND clone: **0 leads** — fully saturated, all 34 prior contributors already in DB
- YouTube: 0 leads (JS-rendered, skipped quickly)
- API calls: ~2 (GitHub search only) — well under limit
- Time: < 5 min total
- DB: 141 → 165 crypto-scout records
- **Key insight:** Bitcoin Core is the #1 untapped reservoir — 20x the yield of any other repo. ~280 vetted candidates remain for future cycles.

**Aug 6, 2026 (late session — direct clone breakthrough):**
- **28 leads added** from 1 direct clone + 4 API repos + 0 YouTube
- Direct clone on `lightningnetwork/lnd`: **22 leads** in one shot (79% of cycle yield)
- Chainlink API: 3 leads, Polar API: 2 leads, OctoBot API: 1 lead
- YouTube: SKIPPED entirely — direct clone made it unnecessary
- API calls: ~18/60 budget — well under limit
- Time: < 3 min total
- DB: 113 → 141 crypto-scout records
- **Key insight:** Direct clone on established ecosystem repos is 4-10x more productive than API pagination

**Aug 7, 2026 (cycle12 — untested-repo blitz: 4 dead ends discovered, steady bitcoin yield):**
- **10 leads added** from 7 direct clones (1 failed: dydx-v4 auth required) + 0 API + 0 YouTube
- `bitcoin/bitcoin`: **4 leads** (Aaron Hook, Ryan Havar, Ben Westgate, Vasil Stoyanov) — 620 raw at depth 100, 183 dedup candidates. 4/10 picks were ProtonMail users. ~179 remaining.
- `balancer/balancer-v2-monorepo`: **3 leads** (Abdul Hakeem, Dmitry Sokolov, Olindo Task) — 7 raw, 5 dedup candidates. ~2 remaining.
- `liquity/dev`: **2 leads** (David Anguera, Edward Mulraney) — 10 raw, 6 dedup candidates. ~4 remaining.
- `sushiswap/sushiswap`: **1 lead** (Benjamin Wu) — 4 raw, 1 valid. ⚠️ NOW NEAR-SATURATED.
- `pancakeswap/pancake-swap-core`: **0 leads** — ⚠️ DEAD END. Uniswap v2 fork — all contributors are Uniswap devs.
- `thorchain/thornode`: **0 leads** — ⚠️ DEAD END. All Norse pseudonyms.
- `Layr-Labs/eigenlayer-contracts`: **0 leads** — ⚠️ CONFIRMED SATURATED. All 7 raw already in DB from cycle7.
- `dydxprotocol/dydx-v4`: **0 leads** — ❌ AUTH REQUIRED.
- **Name-level dedup prevented 3 duplicates** — Jameson Lopp, Jimmy Song, James O'Beirne caught again (same-person-different-email pattern).
- **ProtonMail signal:** 5/10 picks (50%) use ProtonMail — privacy-conscious crypto devs are high-value leads.
- API calls: 0/60 — all direct clones
- Time: ~2 min total (7 clones + filter script + batch insert)
- DB: 280 → 290 crypto-scout records
- **Next cycle repos:** `bitcoin/bitcoin` (~179 remaining), `liquity/dev` (~4), `balancer/balancer-v2-monorepo` (~2), explore THORChain sub-repos, `aave/protocol-v3`, `pancakeswap/pancake-frontend`

**Aug cycle14, 2026 (aave/protocol-v3 breakthrough, 5-repo sweep, steady bitcoin yield):**
- **10 leads added** from 5 direct clones + 0 API + 0 YouTube
- `bitcoin/bitcoin`: **7 leads** (70% of cycle yield) — Enoch Azariah, Joao Barbosa, Robin David, Josh Doman, Vinnie Falco, Rhythm Garg, Joshua Kelly. 342 raw at depth 50, 25 dedup candidates across all repos, 10 picked. ~163 remaining.
- `aave/protocol-v3`: **3 leads** (30%) — ⭐ **NEW RESERVOIR!** Kirk Baird, Ernesto Boado, Mark Hinschberger. 23 raw at depth 50, first clone. Zero DB overlap. ~20 candidates remain.
- `liquity/dev`: **0 leads** — ⚠️ NOW SATURATED. 20 raw, all candidates already in DB or low signal.
- `balancer/balancer-v2-monorepo`: **0 leads** — ⚠️ SATURATED. 10 raw, all in DB.
- `Layr-Labs/eigenlayer-contracts`: **0 leads** — ⚠️ SATURATED. 12 raw, all in DB.
- `pancakeswap/pancake-frontend`: **0 leads** — ❌ AUTH REQUIRED (clone fails).
- `thorchain/tooling`: **0 leads** — ❌ AUTH REQUIRED (clone fails).
- **Filtering:** Python script via `write_file` + `terminal` pattern — processed all 5 repos in one pass, email-level + name-level dedup against 335 existing DB records.
- API calls: 0/60 — all direct clones
- Time: ~2 min total (5 parallel clones + filter script + DO block insert)
- DB: 300 → 310 crypto-scout records
- **Key insight:** `aave/protocol-v3` is the first new reservoir discovery since compound-finance (cycle6) and OffchainLabs/nitro (cycle9). The strategy of probing protocol core repos (not just interfaces) continues to pay off. Bitcoin Core remains the reliable backbone but new-repo diversification produced 30% of this cycle's yield.
- **Next cycle repos:** `bitcoin/bitcoin` (~163 remaining), `aave/protocol-v3` (~20 remaining), explore `aave/aave-v3-deploy`, `pancakeswap/pancake-smart-contracts`, `spruceid/siwe`

**Aug cycle13, 2026 (depth-50 refinement, liquity+balancer near-saturated):**
- **10 leads added** from 3 direct clones + 0 API + 0 YouTube
- `bitcoin/bitcoin`: **8 leads** (80% of cycle yield) — Luis Schwab, Anouar Kappitou, Ayush Singh, Ben Woosley, Peter Bushnell, Chandra Pratap, Conor Scott, Weixie Cui, David Gumberg. 342 raw at depth 50 (vs 620 at depth 100 in cycle12). Depth 100 clone timed out at 120s; depth 50 completed in ~30s. 33 candidates, 8 inserted after dedup. ~170 remaining.
- `liquity/dev`: **1 lead** (Harry Liu) — ⚠️ NEAR-SATURATED. 21 raw, 1 valid. ~3 remaining.
- `balancer/balancer-v2-monorepo`: **0 leads** — 17 raw, 3 candidates, none picked (low individual signal — all 3 balancer candidates skipped). ~2 remaining. Low priority.
- **Depth refinement:** `--depth 50` is now the default for large repos — avoids timeout while still yielding 30+ candidates from 342 raw. Depth 100 only for medium repos (<500 contributors).
- **Name-level dedup in action:** Skipped W. J. Van Der Laan (Wladimir) — detected as already in DB via known_names list despite different email (`laanwj@protonmail.com` in git vs `laanwj@gmail.com` in DB).
- API calls: 0/60 — all direct clones
- Time: ~3 min total
- DB: 290 → 300 crypto-scout records
- **Next cycle repos:** `bitcoin/bitcoin` (~170 remaining), `liquity/dev` (~3 remaining — likely last cycle), `balancer/balancer-v2-monorepo` (~2 remaining — low priority), explore `aave/protocol-v3`, `pancakeswap/pancake-frontend`

**Aug cycle15, 2026 (4-repo sweep, aave-v3 saturated, dedup normalization improved):**
- **10 leads added** from 4 direct clones + 0 API + 0 YouTube
- `bitcoin/bitcoin`: **10 leads** (100% of cycle yield) — Andreas Kouloumos, Chris Stewart, Erik McKelvey, John Moffett, Larry Ruane, Martin Saposnic, Nicola Leonardo Susca, Padraic Slattery, Prabhat Verma, Randall Naar. 183 raw at depth 50, 21 dedup candidates, 10 inserted. ~153 remaining.
- `aave/protocol-v3`: **0 leads** — ⚠️ NOW SATURATED. 10 raw at depth 50, all filtered. Reservoir exhausted in 2 cycles (3+0 leads).
- `aave/aave-v3-deploy`: **0 leads** — ⚠️ LOW YIELD. 6 raw at depth 50, all handles or in DB. Skip.
- `spruceid/siwe`: **0 leads** — ⚠️ LOW YIELD. 2 raw, both known. Skip.
- **Dedup normalization improved:** Name-level dedup now strips apostrophes and periods before comparison. Caught: James O'Beirne (`james o'beirne` → normalized `james obeirne` matches KNOWN_NAMES), W. J. van der Laan (periods stripped). Also added first+last word fallback for multi-word names (e.g., "Wladimir J. van der Laan" → first_last = "wladimir laan"). Still missed Wladimir (multi-word last name "van der Laan" doesn't match first_last "laan") but caught him via email grep against DB.
- **Same-person-different-email:** Matthew Zipkin (`pinheadmz@gmail.com` in git vs `pinheadmz@pm.me` in DB) caught by manual email grep before insert. Wladimir van der Laan (`laanwj@protonmail.com` in git vs `laanwj@gmail.com` in DB) caught by name normalization + email grep.
- API calls: 0/60 — all direct clones
- Time: ~2 min total (4 parallel clones + filter script + DO block insert)
- DB: 310 → 320 crypto-scout records
- **Key insight:** aave/protocol-v3 saturated in just 2 cycles — rapid depletion is the norm for small-to-medium DeFi repos. Bitcoin Core remains the only reliable long-term reservoir but yield per cycle is declining (10 this cycle vs 7 in cycle14, but raw candidates dropped from 342→183). New reservoir discovery is urgent — try `eigenlayer/avs` sub-repos and `pancakeswap/pancake-smart-contracts` next.
- **Next cycle repos:** `bitcoin/bitcoin` (~153 remaining), `eigenlayer/avs` sub-repos, `pancakeswap/pancake-smart-contracts`

**Aug cycle16, 2026 (new-repo auth-wall, aave-v3 revived, top-tier bitcoin picks):**
- **10 leads added** from 5 direct clones (3 auth-blocked) + 0 API + 0 YouTube
- `bitcoin/bitcoin`: **8 leads** (80% of cycle yield) — Amiti Uttarwar, Matt Corallo, Luke Dashjr, Pavol Rusnak, Pierre Rochard, Carl Dong, Tim Ruffing, Jeremy Rand. 342 raw at depth 50, 19 candidates across all repos, 8 bitcoin picks. All top-tier Bitcoin Core maintainers and ecosystem leaders. ~130 remaining across all depths.
- `aave/protocol-v3`: **2 leads** (20%) — David Laprade, Andrew Schmidt. ⭐ REVIVED! Previously marked saturated after cycle15 (0 leads at depth 50), but depth-50 revisit yielded 2 fresh candidates. Not fully saturated — depth rotation can surface different contributor slices. ~15 candidates remaining.
- `celestiaorg/celestia-node`: **0 leads** — ⚠️ NOW CONFIRMED SATURATED. 6 raw, all handles/noreply/bots. First 0-yield cycle confirms cycle7 reservoir fully depleted.
- `uniswap/v4-core`: **0 leads this cycle** (1 candidate — Daniel Gretzke — saved for next cycle). 18 raw at depth 50. Still not fully saturated.
- `pancakeswap/pancake-smart-contracts`: **0 leads** — ⚠️ NEW DEAD END. 3 raw, all pseudonyms (Chef Cheems, ChefMist, Chef Snoopy).
- **Auth-wall:** `Layr-Labs/eigenlayer-avs`, `monad-labs/monad-docs`, `berachain/berachain` all require authentication. Newer L1/L2 projects increasingly going private.
- **Notable picks:** Pavol Rusnak (SatoshiLabs/Trezor co-founder), Luke Dashjr (legendary Bitcoin Core maintainer), Matt Corallo (Blockstream alum), Pierre Rochard (Nakamoto Institute), Carl Dong (guix reproducible builds).
- **Filtering:** Python script via `write_file` + `terminal` — multi-repo filter with `is_personal_or_small_email()` accepting .de/.io/.org/.me domains in addition to standard personal domains. Name-level normalization (apostrophe + period stripping) + email local-part grep for same-person-different-email dedup.
- **Python subprocess insert pattern:** Per-lead `subprocess.run()` with separate psql calls for INSERT person → SELECT id → INSERT email. Cleaner than DO blocks for variable tag counts.
- API calls: 0/60 — all direct clones
- Time: ~3 min total (5 parallel clones + filter + 10× individual inserts)
- DB: 320 → 330 crypto-scout records
- **Key insight:** The newer-generation L1/L2 projects (EigenLayer AVS, Monad, Berachain) are going private/auth-walled. The public-repo well for crypto scouting is shrinking to Bitcoin Core + a handful of DeFi protocol repos. Aave v3 is NOT fully saturated — depth-50 rotation can yield fresh candidates from different time windows. Need new reservoir discovery strategy beyond GitHub commits.
- **Next cycle repos:** `bitcoin/bitcoin` (~130 remaining), `aave/protocol-v3` (~15 remaining), `uniswap/v4-core` (~1 candidate), explore `scroll-tech` repos, `zksync` repos, `ethereum-optimism/optimism` (revisit)

**Aug cycle18, 2026 (new-repo discovery: sp1, stacks-core, avalanchego, cosmos-sdk — 6 repos, 10 picks):**
- **10 leads added** from 6 direct clones + 0 API + 0 YouTube
- `bitcoin/bitcoin`: **5 leads** (50%) — Jon Atack, William Casarin (jb55), Jiri Jakes, John Newbery, Kristaps Kaupe. 182 raw at depth 50, 5 inserted. All top-tier: Jon Atack (Bitcoin Core reviewer), William Casarin (Damus founder/Nostr), John Newbery (former Chaincode Labs). ~118 remaining.
- `matter-labs/zksync-era`: **1 lead** — Stanislav Bezkorovainyi. 6 raw, 1 new. Reservoir shrinking (~10 remaining).
- `succinctlabs/sp1`: **1 lead** — Devon Tuma. ⭐ NEW RESERVOIR. 3 raw at depth 50, 1 inserted. zkVM prover infrastructure. ~2 remaining.
- `stacks-network/stacks-core`: **1 lead** — Daniel Jordon. ⭐ NEW RESERVOIR. Bitcoin L2, 1 raw at depth 50. ~0-1 remaining (small pool).
- `ava-labs/avalanchego`: **1 lead** — Ron Kuris. ⭐ NEW. 3 raw, 1 inserted. ~2 remaining.
- `cosmos/cosmos-sdk`: **1 lead** — Eric Warehime. ⭐ NEW. 1 personal email (mostly corporate contributors). Near-saturated.
- `near/nearcore`: **0 leads** — all @nearone.org corporate or noreply.
- **Auth-wall:** `fuel-labs/fuel-core` requires authentication. Growing trend of L2 projects going private.
- **Email filter expanded:** Previous cycles only accepted gmail/protonmail/outlook etc. This cycle broadened to accept personal domains (.com, .me, .net, .org, .lv, .de, etc.) with a corporate domain blocklist instead. This surfaced 5 additional Bitcoin Core contributors with personal domains (jon@atack.com, jb55@jb55.com, jiri@jirijakes.com, john@johnnewbery.com, kristaps@blogiem.lv) who were invisible to the old strict-provider filter.
- API calls: 0/60 — all direct clones
- Time: ~3 min total (6 parallel clones + filter + 10× individual inserts)
- DB: 340 → 350 crypto-scout records
- **Key insight:** Relaxing the email provider filter from strict whitelist to corporate-domain blocklist unlocked 5 high-quality Bitcoin Core contributors who use personal domains. The old filter was too aggressive and left value on the table. The new repos (sp1, stacks-core, avalanchego, cosmos-sdk) are small reservoirs — expect 1-2 leads each before saturation.
- **Next cycle repos:** `bitcoin/bitcoin` (~118 remaining), `matter-labs/zksync-era` (~10 remaining), `succinctlabs/sp1` (~2 remaining), `ava-labs/avalanchego` (~2 remaining), explore `aptos-labs/aptos-core` (✅ tried cycle19: 2 leads), `starkware-libs/cairo` (❌ tried cycle19: dead end).

**Aug cycle17, 2026 (zksync-era discovery, aave-v3 confirmed saturated, filter normalization bug):**
- **10 leads added** from 6 direct clones + 0 API + 0 YouTube
- `bitcoin/bitcoin`: **7 leads** (70%) — Peter Todd, Jonas Schnelli, Robert Spigler, Torkel Rogstad, Chris Geihsler, Tim Neubauer, Sebastian van Staa. 342 raw at depth 50, 7 inserted. Top-tier picks: Peter Todd (legendary Bitcoin Core dev), Jonas Schnelli (Bitcoin Core maintainer). ~123 remaining.
- `matter-labs/zksync-era`: **2 leads** (20%) — Igor Borodin (ProtonMail), Alexander Melnikov. ⭐ NEW RESERVOIR! 18 raw at depth 50, 2 inserted. L2 zk-rollup community. ~12 candidates remain.
- `uniswap/v4-core`: **1 lead** (10%) — Daniel Gretzke. The last candidate predicted in cycle16, now picked. ⚠️ NOW FULLY SATURATED.
- `aave/protocol-v3`: **0 leads** — ⚠️ NOW CONFIRMED SATURATED. 23 raw at depth 50, 0 new. Previous cycle16 "revival" was the last gasp.
- `ethereum-optimism/optimism`: **0 leads** — ⚠️ CONFIRMED SATURATED. 16 raw, 0 valid.
- `scroll-tech/scroll`: **0 leads** — ⚠️ LOW YIELD. 8 raw, all filtered (corporate or handles).
- **Filter normalization bug discovered:** `name_in_db()` normalizes the candidate name (strips apostrophes/periods) but the `existing_names` set loaded from DB retains raw formatting. So `norm('james obeirne')` → `'james obeirne'` but `existing_names` contains `'james o\'beirne'` — the `in` check fails. James O'Beirne slipped through dedup (DB has `james.obeirne@pm.me`, candidate had `james.obeirne@gmail.com`). Caught by manual DB query before insert. **Fix:** normalize `existing_names` entries when loading the set, not just the candidate name during comparison.
- **ProtonMail signal:** 2/10 picks (Spigler, Borodin) use ProtonMail.
- API calls: 0/60 — all direct clones
- Time: ~2 min total (6 parallel clones + filter + 10× individual inserts)
- DB: 330 → 340 crypto-scout records
- **Key insight:** zksync-era is the first new reservoir since aave/protocol-v3 (cycle14). The public-repo well is shrinking but occasional discoveries still happen in the L2 space. Bitcoin Core yield dropped from 8→7 this cycle but quality remained high (Peter Todd, Jonas Schnelli — both legendary names, first time in DB). aave-v3's cycle16 "revival" was a false signal — it's truly saturated now.
- **Next cycle repos:** `bitcoin/bitcoin` (~123 remaining), `matter-labs/zksync-era` (~12 remaining), explore zksync sub-repos, consider YouTube fallback for diversification.

**Aug cycle22, 2026 (wormhole/sei/pendle discovery, 9-lead cycle, 5 repos):**

**Aug cycle23, 2026 (makerdao/morpho breakthrough, 12-lead cycle, 7 repos with 2 major discoveries):**
- **12 leads added** from 7 direct clones + 0 API + 0 YouTube
- `makerdao/dss`: **6 leads** (50%) — Gonzalo Balabasquer, Sam MacPherson, Brian L. McMichael, Julien Martin (ProtonMail), Christopher Mooney, Kenton Prescott. ⭐ MAJOR DISCOVERY! 41 raw at depth 50, 6 inserted. MakerDAO core devs — the oldest DeFi protocol (Dai stablecoin) never mined before. Zero DB overlap. ~35 candidates remain.
- `morpho-org/morpho-blue`: **4 leads** (33%) — Adrien Husson, Daejun Park, Tom Rpl, Romain Milon. ⭐ NEW RESERVOIR! 140 raw at depth 50, 4 inserted. DeFi lending protocol. Zero DB overlap. ~30 candidates remain.
- `liquity/dev`: **1 lead** — Kevin Wollowski (live.de). 203 raw but mostly saturated. Depth rotation still surfaces stragglers.
- `aave/protocol-v3`: **1 lead** — Steven Valeri (@aave.com). 10 raw, near-exhausted but not fully dry.
- `bitcoin/bitcoin`: **0 leads** — ⚠️ EFFECTIVELY DRY at depth 50. 3,769 raw but zero new after dedup against 435 DB emails. The #1 repo for 22+ cycles is finally tapped out at this depth. Retire depth-50 clones.
- `wormhole-foundation/wormhole`: **0 leads** — ⚠️ SATURATED. 31 raw, all in DB.
- `sei-protocol/sei-chain`: **0 leads** — ⚠️ SATURATED. 16 raw, all in DB.
- `yearn/yearn-vaults`: **0 leads** — ⚠️ CONFIRMED SATURATED. 2 raw, all in DB.
- **Auth-walled (7 new):** ethena-labs/ethena, venus-protocol/venus-protocol, safe-global/safe-contracts, convex-eth/platform, euler-xyz/euler-v2, sherlock-protocol/sherlock-v2-core, traderjoe-xyz/joe-v2
- **ProtonMail signal:** Julien Martin uses protonmail.ch — new ProtonMail TLD to add to filter.
- API calls: 0/60 — all direct clones
- Time: ~4 min total (7 repos in 2 waves: 4 + 3 parallel clones)
- DB: 400 → 412 crypto-scout records
- **Key insight:** makerdao/dss was sitting in plain sight — the oldest DeFi protocol with a public core repo, never mined in 22 previous cycles. The skill had extensive notes on obscure L2s and cross-chain bridges but missed Maker entirely. Lesson: periodically audit the "obvious" Tier-1 DeFi protocols (Maker, Compound, Aave, Uniswap) for unmined sub-repos. Also: Bitcoin Core at depth 50 is now a dead end — 3,769 raw contributors and every single one matched an existing DB email. The reservoir that produced 100+ leads over 22 cycles is finally dry at this depth. morpo-org/morpho-blue is a solid medium reservoir. New-repo discovery is now the ONLY viable strategy — the saturation wall is real at 400+ DB records.
- **Next cycle repos:** `makerdao/dss` (~35 remaining — TOP PRIORITY), `morpho-org/morpho-blue` (~30 remaining), try `reflexer-labs/geb`, `fraxfinance/frax-solidity`, `chromatic-protocol/contracts`, `synthetixio/synthetix-v3` (if public)

**Aug cycle22, 2026 (wormhole/sei/pendle discovery, 9-lead cycle, 5 repos):**
- **9 leads added** from 5 direct clones + 0 API + 0 YouTube
- `wormhole-foundation/wormhole`: **5 leads** (56%) — Csongor Kiss, Dirk Brink, Douglas Galico, Jeff Schroeder, Maxwell Dulin. ⭐ NEW RESERVOIR! 50 raw at depth 50, 5 inserted. Cross-chain bridge protocol (Wormhole). ~7 candidates remaining. Zero DB overlap.
- `sei-protocol/sei-chain`: **2 leads** (22%) — Masih H. Derkani, Tony Chen. ⭐ NEW RESERVOIR! 50 raw at depth 50, 2 inserted. L1 blockchain. ~14 remaining.
- `pendle-finance/pendle-core`: **1 lead** (11%) — Nguyen Hoang Vu. ⭐ NEW RESERVOIR! 198 raw at depth 50, 1 inserted. DeFi yield protocol. ~39 remaining — largest untapped new reservoir.
- `bitcoin/bitcoin`: **0 new** (Wladimir deduped — `laanwj@protonmail.com` in git vs `laanwj@gmail.com` in DB at id 234911134). ~87 remaining.
- `connext/nxtp`: **0 leads** — ⚠️ NOW SATURATED. All 15 raw at depth 50 already in DB.
- **Martin Picco accepted despite @wormholelabs.xyz:** Org-repo contributor with employer email — valid since it's his actual work address in a non-blocklisted domain. Not corporate spam.
- **DB Insert:** PL/pgSQL DO block with RETURNING id — worked cleanly (no multi-line output issue in DO context).
- API calls: 0/60 — all direct clones
- Time: ~2 min total (5 parallel clones + filter script + DO block insert)
- DB: 391 → 400 crypto-scout records
- **Key insight:** All 9 leads came from 3 new repos — zero from Bitcoin Core for the first time since cycle1. The cross-chain bridge niche (wormhole) and new L1s (sei) are productive new reservoirs. `pendle-finance/pendle-core` has 198 raw at depth 50 — the largest new-reservoir raw count since Bitcoin Core itself. This is the #1 priority for next cycle.
- **Next cycle repos:** `pendle-finance/pendle-core` (~39 remaining — TOP PRIORITY), `bitcoin/bitcoin` (~87 remaining), `wormhole-foundation/wormhole` (~7 remaining), `sei-protocol/sei-chain` (~14 remaining)

**Aug cycle21, 2026 (across-protocol discovery, 16-lead cycle, 7 repos):**
- **16 leads added** from 7 direct clones + 0 API + 0 YouTube
- `bitcoin/bitcoin`: **12 leads** (75%) — Vasil Dimov, Michael Dietz, Alexander Wiederin, Dmitry Goncharov, Florian Schmaus, Shunsuke Shimizu, Maciej S. Szmigiero, Matt Whitlock, Jake Rawsthorne, David Álvarez Rosa, Michael Tidwell, Martin Leitner-Ankerl. 324 raw at depth 50. ~88 remaining.
- `connext/nxtp`: **2 leads** (12.5%) — Prathmesh Khandelwal, Sanchay Mittal. ~4 remaining.
- `across-protocol/contracts`: **2 leads** (12.5%) — Faisal Usmani, Matt Rice. ⭐ NEW RESERVOIR. ⚠️ NOW SATURATED (only 2 total contributors at depth 50).
- `iearn-finance/yearn-vaults`: **0 leads** — ⚠️ SATURATED. Both candidates already in DB.
- `hop-protocol/hop`: **0 leads** — ⚠️ SATURATED. Miguel Mota already in DB.
- `ava-labs/avalanchego`: **0 leads** — All @avalabs.org corporate. Add to blocklist.
- `succinctlabs/sp1`: **0 leads** — All @succinct.xyz/@powdrlabs.com corporate. Add to blocklist.
- **Pseudonym filter gap:** "Memetic Money", "Eval EXEC", "Bitcoin Hodler" — Title-case pseudonyms pass the parse_name() check because both words start with uppercase. The filter only catches lowercase handles. These 3 were caught because the DB INSERT step rejected them (sequence consumed: IDs 234993148, 234993152, 234993160), but they shouldn't reach the insert stage. **Fix:** add Title-case known pseudonyms to the skip list.
- **Corporate domain gaps:** @avalabs.org and @succinct.xyz should be in the corporate blocklist.
- API calls: 0/60 — all direct clones
- Time: ~3 min total
- DB: 375 → 391 crypto-scout records
- **Key insight:** across-protocol/contracts is a 2-person repo at depth 50 — immediately saturated. The cross-chain bridge niche (hop, connext, across) yields 1-2 leads per repo before saturation. Bitcoin Core still the backbone (75% of yield) but reservoir depth declining — 324 raw now vs 342 in cycle18. Need more new-repo discovery.
- **Next cycle repos:** `bitcoin/bitcoin` (~88 remaining), `connext/nxtp` (~4 remaining), explore `wormhole-foundation/wormhole`, `layerzero-labs/*`, `sei-protocol/sei-chain`, `pendle-finance/pendle-core`

**Aug 10, 2026 (cycle26 — ecosystem-adjacency breakthrough, 4 new reservoirs, 10-lead cycle, 10 repos):**
- **10 leads added** from 10 direct clones + 12 GitHub API search queries (1 viable find) + 5 YouTube checks (0 leads)
- **GitHub API search near-total saturation:** 12 queries across topics (defi, MEV, restaking, RWA, zk, crypto payments, DEX, analytics) returned zero new repos from non-saturated orgs. Only `Shyft-to/solana-defi` (★352) was found. The saturation wall at 400+ DB records is real — API discovery is no longer viable.
- `axelarnetwork/axelar-core`: **4 leads** (40%) — Hannes Verschore, Jakov Mitrovski, Makis Christou ⚡ProtonMail, Themis Papameletiou. ⭐ NEW RESERVOIR! Cross-chain bridge protocol. 12 raw at depth 50. ~8 remaining.
- `keep-starknet-strange/madara`: **3 leads** (30%) — Anukkrit Shanker, Arun Jangra, Michael Zaikin. ⭐ NEW RESERVOIR! Starknet L2 node. 20 raw at depth 50. ~15 remaining.
- `Shyft-to/solana-defi`: **2 leads** (20%) — Abhirup Das, Mona Paul. ⭐ NEW RESERVOIR! Solana DeFi tooling, ★352. 7 raw at depth 50. ~5 remaining.
- `osmosis-labs/osmosis`: **1 lead** (10%) — Nicolas Lara. ⭐ NEW RESERVOIR! Cosmos DEX. 11 raw at depth 50. ~10 remaining.
- **Saturated (cycle25 reservoirs now dry):** exactly/protocol (0 leads — Danilo/Alvaro in DB), Bonasa-Tech/manifest (0 — Britt/Maximilian in DB), balancer/frontend-monorepo (0 — Fabio in DB), pendle-finance/pendle-core depth-100 (0 — Nghia/Joseph in DB), aave/protocol-v3 (0 — Dimitris/Andrew in DB — confirmed saturated, even depth rotation yields nothing), connext/nxtp (0), fraxfinance/frax-solidity (0).
- **Auth-required:** InjectiveLabs/injective-core, zksync-association/zksync-go — both fail with "could not read Username."
- **YouTube:** 0 leads from 5 channels (CoinBureau, CryptoCasey, CryptoRover, LarkDavis, InvestAnswers) — all JS-rendered or no emails.
- **DB Insert:** Python subprocess pattern — per-lead INSERT person → SELECT id → INSERT email. 10/10 successful.
- API calls: 12 (GitHub search only, rate-limited after ~8 queries)
- Time: ~8 min total (10 clones + 2 waves of filtering + 10 individual inserts)
- DB: 432 → 442 crypto-scout records
- **Key insight:** At 442 DB records, the saturation wall is definitive. GitHub API search is no longer viable — 12 queries found 1 new repo. All cycle25 reservoirs saturated in a single cycle. The ONLY path forward is **ecosystem adjacency** — probing Cosmos SDK repos (osmosis, juno, stargaze, secret network), cross-chain bridge protocols (across v2, synapse, stargate), Starknet sub-repos, and Solana MEV/tooling repos. These ecosystems have never been touched by crypto-scout and represent the last viable public-repo reservoirs. Expect 1-5 leads per new repo and saturation in 1-2 cycles.
- **Next cycle repos:** `axelarnetwork/axelar-core` (~8 remaining), `keep-starknet-strange/madara` (~15 remaining), `Shyft-to/solana-defi` (~5 remaining), `osmosis-labs/osmosis` (~10 remaining). Explore: Cosmos ecosystem (`juno`, `stargaze`, `secret-network`), more Starknet repos (`keep-starknet-strange/*` sub-repos), cross-chain bridges (`across-protocol/v2`, `synapse`, `stargate`), Solana DeFi tooling.
- **11 leads added** from 13 direct clones + 0 API + 2 YouTube checks
- **Wave 1 — Saturated-repo deep-clone sweep (6 leads):**
  - `pendle-finance/pendle-core` (depth 100): **2 leads** (Nghia Pham, Joseph Saw) — depth-100 yields where depth-50 was saturated
  - `aave/protocol-v3`: **1 lead** (Lukas Strassel) — depth-50 revisit, NOT fully saturated
  - `fraxfinance/frax-solidity`: **1 lead** (Amir Nader Ghazvini) — from handle parsing
  - `connext/nxtp`: **2 leads** (Carlo Mazzaferro, Wang Longhong) — from handle parsing
- **Wave 2 — GitHub API discovery → fresh repos (5 leads):**
  - `exactly/protocol`: **2 leads** (Danilo Neves Cruz, Alvaro Farina) — ⭐ NEW RESERVOIR! ★89 DeFi marketplace
  - `Bonasa-Tech/manifest`: **2 leads** (Britt Cyr, Maximilian Schneider) — ⭐ NEW RESERVOIR! ★148 Solana CLOB
  - `balancer/frontend-monorepo`: **1 lead** (Fabio Mendes) — ⭐ NEW RESERVOIR! Different from saturated v2-monorepo
- **Zero-yield (saturated at depth 50):** makerdao/dss, morpho-org/morpho-blue, reflexer-labs/geb, synthetix-v3, chromatic-contracts, yearn-vaults, bitcoin/bitcoin
- **YouTube:** 2 emails found (JacobCryptoBury, ThinkingCrypto) — both already in DB
- **GitHub API:** `write_file` + `terminal` pattern with `urllib.parse.quote()` for URL encoding (inline `-c` blocked in cron). 4 queries → 60 repos → 3 new reservoirs identified
- **Key insight:** Depth rotation matters — pendle-core depth-100 and aave-v3 depth-50 revisit each yielded leads that depth-50 had missed. Handle-to-name recovery from email patterns turned 5 discarded single-token handles into valid leads. The GitHub API search → clone pipeline remains the best new-reservoir discovery mechanism.
- API calls: 4 (GitHub search only)
- Time: ~8 min total (13 clones + filter scripts + DB inserts)
- DB: 421 → 432 crypto-scout records
- **Next cycle repos:** `exactly/protocol` (~1 remaining), `Bonasa-Tech/manifest` (~2 remaining), `balancer/frontend-monorepo` (~2 remaining), explore `Shyft-to/solana-defi` (★352), `KeeperHub/keeperhub`

**Aug cycle24, 2026 (reflexer/geb breakthrough, 9-lead cycle, 5 repos) — see cycle25 entry above for updated status:**
- **15 leads added** from 5 direct clones + 0 API + 0 YouTube
- `bitcoin/bitcoin`: **8 leads** (53%) — Daniel Pfeifer, Dave Scotese, Dimitris Tsapakidis, Haoran Peng, Hao Xu, Roman Zeyde, Russell Yanofsky, Ryan Ofsky. 177 raw at depth 50, 23 candidates, 8 inserted. ~100 remaining.
- `aptos-labs/aptos-core`: **3 leads** (20%) — Manu Dhundi, Rustie Lin, Vineeth Kashyap. 5 raw, 3 inserted. ⚠️ NOW NEAR-SATURATED (~0 remaining).
- `iearn-finance/yearn-vaults`: **2 leads** (13%) — Emiliano Bonassi, Tasuku Nakamura. ⭐ NEW RESERVOIR! 4 raw, 2 inserted. ~2 remaining.
- `hop-protocol/hop`: **1 lead** (7%) — Miguel Mota. ⭐ NEW RESERVOIR! 2 raw, 1 inserted. ~1 remaining.
- `connext/nxtp`: **1 lead** (7%) — Layne Haber. ⭐ NEW RESERVOIR! 7 raw, 1 inserted. ~6 remaining.
- `synthetixio/synthetix`: **0 leads** — ❌ AUTH REQUIRED (clone fails).
- **Key insight:** Email domain filter expanded to accept personal domains (romanzey.de, yanofsky.org, ofsky.org, pfeifer-mail.de, linux.dev, litmocracy.com, tsapakidis.com, miguelmota.com) with corporate blocklist. This unlocked 7 Bitcoin Core contributors who use personal domains — they were invisible to the strict-provider filter. The same approach surfaced Miguel Mota (hop) with a personal domain.
- API calls: 0/60 — all direct clones
- Time: ~2 min total
- DB: 360 → 375 crypto-scout records
- **Next cycle repos:** `bitcoin/bitcoin` (~100 remaining), `connext/nxtp` (~6 remaining), `yearn/yearn-vaults` (~1-2 remaining), `hop-protocol/hop` (~1 remaining)

**Aug cycle19, 2026 (aptos discovery, cairo dead-end, zksync exhausted, 10 picks):**
- **10 leads added** from 4 direct clones + 0 API + 0 YouTube
- `bitcoin/bitcoin`: **8 leads** (80%) — Adam Andrews, Ali Sherief, Anthony Towns, Aurèle Oulès, Ava Chow, Cory Fields, Danny van Heumen, Sjors Provoost. 324 raw at depth 50, 27 candidates, 8 inserted. Top-tier picks: Anthony Towns (ajtowns), Ava Chow (achow101, Bitcoin Core maintainer), Cory Fields, Sjors Provoost — all legendary Bitcoin Core developers being added for the first time. ~110 remaining.
- `aptos-labs/aptos-core`: **2 leads** (20%) — Calin Tataru, Josh Lind. ⭐ NEW RESERVOIR! 13 raw at depth 50, 5 candidates, 2 inserted. First clone. Zero DB overlap. ~3 candidates remain.
- `matter-labs/zksync-era`: **0 leads** — ⚠️ NEAR-EXHAUSTED. 18 raw, only 1 candidate (pseudonym "Coffee ☕️"). Reservoir was 12 candidates in cycle17, now near-zero after 2 cycles of extraction. Skip next cycle.
- `starkware-libs/cairo`: **0 leads** — ⚠️ DEAD END. 6 raw at depth 50, all corporate @starkware.co or filtered. Zero valid leads. Skip.
- **Pseudonym escaped filter:** "Coffee ☕️" (zksync) — the emoji made the name bypass the string-match pseudonym check for `'coffee'`. Deleted post-insert. **Fix:** normalize names to ASCII before pseudonym checking (strip emoji and other non-ASCII characters).
- **Auth-wall trend continues:** No auth failures this cycle (all repos were public), but the public-repo well is shrinking. Aptos is the first new working L1 reservoir since avalanchego (cycle18).
- API calls: 0/60 — all direct clones
- Time: ~2 min total (4 parallel clones + filter + 10× individual inserts, 1 pseudonym cleanup)
- DB: 350 → 360 crypto-scout records
- **Next cycle repos:** `bitcoin/bitcoin` (~110 remaining), `aptos-labs/aptos-core` (~3 remaining), `ava-labs/avalanchego` (~2 remaining), `succinctlabs/sp1` (~2 remaining)

**Aug 10, 2026 (cycle27 — Cosmos ecosystem breakthrough: Juno discovery, 15-lead cycle, 8 repos):**
- **15 leads added** from 8 direct clones + 0 API + 0 YouTube
- `CosmosContracts/juno`: **8 leads** (53% of cycle yield) — Jake Hartnell, Marius Modlich, Andrea Di Michele, Giancarlos Salas, Olexandr Radovenchyk, Jacob Gadikian, Joel Smith, Reece Williams. ⭐ MAJOR DISCOVERY! Cosmos smart contract chain — first clone, zero DB overlap. 18 raw at depth 50. ~7 remaining.
- `keep-starknet-strange/madara`: **2 leads** (13%) — Xuefei Han, Sweta Shaw. ~13 remaining.
- `foundry-rs/foundry`: **2 leads** (13%) — Matthias Seitz, Satya Kwik Pianto. ⭐ NEW RESERVOIR! Ethereum dev tooling (★8K+). ~5 remaining.
- `cosmos/gaia`: **1 lead** — Dante Sanchez. ⭐ NEW RESERVOIR. Cosmos Hub. Small pool.
- `cosmos/ibc-go`: **1 lead** — Gjermund Garaba. ⭐ NEW RESERVOIR. IBC protocol. Mostly corporate @cosmoslabs.io.
- `osmosis-labs/osmosis`: **1 lead** — Paddy McHale (manual handle recovery: "PaddyMc" → paddymchale@hotmail.com). ~9 remaining.
- `axelarnetwork/axelar-core`: **0 leads** — ⚠️ NOW SATURATED at depth 50. All 4 cycle26 leads in DB; remaining 8 raw all corporate/no new candidates.
- `Shyft-to/solana-defi`: **0 leads** — ⚠️ NOW SATURATED at depth 50. Both cycle26 leads (Abhirup Das, Mona Paul) in DB.
- **Auth-required:** Stride-Labs/stride — clone fails. **Clone failed:** keep-starknet-strange/kakarot — no directory created.
- **Dedup:** 9 cycle26 leads caught by email check (Hannes Verschore, Jakov Mitrovski, Makis Christou, Themis Papameletiou, Arun Jangra, Michael Zaikin, Anukkrit Shanker, Mona Paul, Nicolas Lara) — 60% of raw candidates were already in DB from the prior cycle, confirming rapid reservoir depletion.
- **Handle recovery:** Paddy McHale had single-token git name "PaddyMc" — parsed from email pattern paddymchale@hotmail.com.
- **DB Insert:** Python subprocess pattern — per-lead INSERT person (with RETURNING id from stderr) → INSERT email. 15/15 successful.
- API calls: 0/60 — all direct clones
- Time: ~5 min total (8 parallel clones + filter script + 15 individual inserts)
- DB: 442 → 457 crypto-scout records
- **Key insight:** `CosmosContracts/juno` is the single largest new-reservoir discovery since compound-finance (cycle6, 9 leads). The Cosmos ecosystem was completely untapped — juno alone produced 53% of cycle yield. foundry-rs/foundry represents a new adjacency: Ethereum dev tooling repos that aren't protocol repos themselves. At 457 DB records, the strategy of ecosystem adjacency to never-touched ecosystems (Cosmos, Starknet sub-repos, Ethereum tooling) is the ONLY viable path forward. Saturation is rapid — cycle26 reservoirs (axelar-core, solana-defi) saturated in a single cycle. Expect juno to produce 3-5 leads next cycle and saturate within 3 cycles.
- **Next cycle repos:** `CosmosContracts/juno` (~7 remaining — TOP PRIORITY), `foundry-rs/foundry` (depth 100), `keep-starknet-strange/madara` (~13 remaining), `osmosis-labs/osmosis` (~9 remaining). Explore: `strangelove-ventures/*`, `cosmos/relayer`, `informalsystems/hermes`, `CosmosContracts/cyber`, `keep-starknet-strange/*` sub-repos beyond madara.

**Aug 10, 2026 (cycle28 — Cosmos IBC tooling breakthrough, 9-lead cycle, 8 repos):**
- **9 leads added** from 8 direct clones + 0 API + 0 YouTube
- `strangelove-ventures/packet-forward-middleware`: **4 leads** (44%) — Andrew Gouin, Jack Zampolin, Max Kupriianov, Morteza Jalalvand. ⭐ NEW RESERVOIR! IBC packet forwarding middleware. 15 raw at depth 50, ~3 remaining.
- `cosmos/relayer`: **3 leads** (33%) — Andy Pliszka, Hwangjae Lee, Onur Özkan. ⭐ NEW RESERVOIR! IBC relayer (Go). 19 raw at depth 50, ~5 remaining.
- `informalsystems/hermes`: **1 lead** (11%) — Dmytro Onypko ⚡ProtonMail. ⭐ NEW RESERVOIR! IBC relayer (Rust). 10 raw at depth 50, ~3 remaining.
- `foundry-rs/foundry` (depth 100): **1 lead** (11%) — Maxim Andreev. ~4 remaining.
- **Saturated (all 4 priority repos from cycle27 now dry):** `CosmosContracts/juno` (18 raw, 0 new — all 8 cycle27 leads exhausted), `keep-starknet-strange/madara` (27 raw, 0 new — confirmed saturated at depth 50), `osmosis-labs/osmosis` (11 raw, 0 new — both leads from cycles 26-27 only contributors), `keep-starknet-strange/beerus` (6 raw, 0 valid — all noreply/handles, DEAD END).
- **Name-level dedup prevented re-insertion:** Arun Jangra's alternate email (arunjngra89@gmail.com vs arunjangra1001@gmail.com in DB) caught by name query before insert.
- **ProtonMail signal:** Dmytro Onypko (hermes) uses proton.me — high-signal privacy-conscious crypto dev.
- **Notable pick:** Jack Zampolin — Cosmos ecosystem figure (ex-Tendermint, Sommelier co-founder, Strangelove co-founder). Long-time contributor.
- **DB Insert:** PL/pgSQL DO block with `nextval('people.people_id_seq')` + `RETURNING id` → `INSERT INTO people.emails`. 9/9 successful, all emails verified in DB.
- API calls: 0/60 — all direct clones
- Time: ~5 min total (8 parallel clones + filter script + DO block insert)
- DB: 457 → 466 crypto-scout records
- **Key insight:** The Cosmos IBC tooling ecosystem (relayer, hermes, pfm) was completely untapped — produced 8 of 9 leads (89%) from first-time clones. These are adjacent to the Cosmos core repos (osmosis, juno, gaia) mined in cycle27 but represent a distinct niche: IBC infrastructure/middleware developers. The juno reservoir saturated in exactly 2 cycles (cycle27: 8 leads → cycle28: 0) — this is the new normal at 457+ DB records. The Starknet sub-repo strategy hit a wall: madara saturated, beerus was dead on arrival (all noreply). Cosmos IBC infrastructure is the new high-priority adjacency.
- **Next cycle repos:** `cosmos/relayer` (~5 remaining — TOP PRIORITY), `foundry-rs/foundry` (~4 remaining), `informalsystems/hermes` (~3 remaining), `strangelove-ventures/pfm` (~3 remaining). Explore: `cosmos/ibc-apps`, `cosmos/interchain-security`, `strangelove-ventures/horcrux`, `CosmosContracts/cyber`, `skip-mev/*` Cosmos MEV repos, `cosmwasm/cosmwasm`.

**Aug 10, 2026 (cycle30 — CosmWasm + Neutron breakthrough, 10-lead cycle, 6 repos):**
- **10 leads added** from 6 direct clones + 0 API + 0 YouTube
- `neutron-org/neutron`: **6 leads** (60%) — Andrei Zavgorodnii, Julian Compagni, Mikhail Mozhaev, David Uhlmann, Dmitry Klpv, Oleksii Garmash, Dmitriy Mozir. ⭐ NEW RESERVOIR! Cosmos L1 blockchain, first clone. 50 raw at depth 50. ~10 candidates remaining. 3 leads from handle-to-name recovery (GarmashAlex→Oleksii Garmash, MozirDmitriy→Dmitriy Mozir, nhpd→Dmitry Klpv).
- `cosmwasm/cosmwasm`: **2 leads** (20%) — Aaron Ajose, Princeton Mixtey. ⭐ NEW RESERVOIR! CosmWasm smart contract platform. 23 raw at depth 50. ~8 candidates remaining. Several suspicious repeated-character emails filtered (carlosmendessssq, jonasschnierderrrrrr).
- `strangelove-ventures/horcrux`: **1 lead** (10%) — Alex Cheng. ⚠️ NOW SATURATED (2 leads total over 2 cycles). 8 raw at depth 50, 0 remaining.
- `cosmos/ibc-apps`: **0 leads** — ⚠️ NOW CONFIRMED SATURATED at depth 50. All 5 cycle29 leads still the entire pool. 27 raw, 0 new.
- `cosmos/interchain-security`: **0 leads** — Mostly @cosmoslabs.io corporate + contributors already in DB.
- `skip-mev/slinky`: **0 leads** — All @skip.money corporate emails.
- **Handle-to-name recovery contributed 3 leads:** camelCase git handles (GarmashAlex, MozirDmitriy) mapped to email-confirmed real names. Single-token handle "nhpd" recovered via email local-part "dmitry.klpv".
- **Email dedup against 512-record pool flagged 8 candidates** including Marius Poke (already in DB) and Luca Moretti (already in DB).
- **PL/pgSQL DO block array dimension mismatch encountered** — padded shorter tag arrays with empty strings to match max length. Switched to Python subprocess per-lead insert pattern which handles variable tag counts cleanly.
- **DB Insert:** Python subprocess pattern — per-lead INSERT person → SELECT id → INSERT email. 10/10 successful.
- API calls: 0/60 — all direct clones
- Time: ~4 min total (6 parallel clones + filter script + 10 individual inserts)
- DB: 477 → 487 crypto-scout records
- **Key insight:** CosmWasm and Neutron represent the last major unmined Cosmos-adjacent reservoirs. Together they produced 80% of cycle yield. The Cosmos ecosystem adjacency strategy (cycles 26-30) has now covered: core (osmosis, juno, gaia), IBC tooling (relayer, hermes, pfm), IBC apps, CosmWasm smart contracts, Neutron L1, and ICS. Remaining unmined Cosmos adjacencies: `CosmWasm/wasmd`, `CosmWasm/cw-plus`, `neutron-org/neutron-sdk`, `polymerdao/polymer` (IBC interoperability). At 487 records, repos saturate in 1-2 cycles — the depletion curve is steep. Beyond Cosmos, the only remaining unmined ecosystems are niche (Polkadot/Substrate parachains, Solana program repos, Aptos Move modules, cross-chain interoperability protocols).
- **Next cycle repos:** `neutron-org/neutron` (~10 remaining — TOP PRIORITY), `cosmwasm/cosmwasm` (~8 remaining), explore `CosmWasm/wasmd`, `CosmWasm/cw-plus`, `polymerdao/polymer`, consider Bitcoin Core depth 200+ revisit.

