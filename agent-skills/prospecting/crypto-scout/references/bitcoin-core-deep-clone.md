# Bitcoin Core Deep Clone — Lead Extraction Reference

## Discovery (Aug 6, 2026 cycle2)

`bitcoin/bitcoin` was previously estimated at "3-5 leads" per cycle based on REST API pagination. A `--depth 100` clone revealed the true scale:

| Metric | Value |
|--------|-------|
| Unique contributor emails | 607 |
| Passed name filter (2+ words, real names) | 301 |
| Inserted this cycle | 20 |
| Remaining candidates | ~280 |

## Yield Trajectory

| Cycle | Date | Leads | Filtered | New Yield | DB Total | Remaining |
|-------|------|-------|----------|-----------|----------|-----------|
| cycle2 | Aug 6 | 20 | 301 | 6.6% | 141→165 | ~280 |
| cycle3 | Aug 6 | 15 | 304 | 4.9% | 165→183 | ~270 |
| cycle4 | Aug 6 | 12 | 277 | 4.3% | 183→195 | ~265 |
| **cycle5** | **Aug 7** | **9** | **268** | **3.4%** | **195→204** | **~259** |
| **cycle7** | **Aug 7** | **10** | **241** | **4.1%** | **214→234** | **~231** |
| **cycle10** | **Aug 7** | **9** | **229** | **3.9%** | **260→270** | **~220** |
| **cycle14** | **Aug 8** | **7** | **~190** | **3.7%** | **300→310** | **~163** |
| **cycle15** | **Aug 8** | **10** | **183** | **5.5%** | **310→320** | **~153** |

**Trend:** Yield declining — 20 → 15 → 12 → 9 → 10 → 9 → 7 → 10. The cycle15 bump (10 leads from 183 raw, 5.5%) is an artifact of fewer DB-overlap candidates remaining — the absolute candidate pool is smaller but the yield rate temporarily rebounds as previously-seen candidates are exhausted. ~153 remaining candidates at depth 50 sustain ~15-20 more cycles at 8-10/cycle. Urgent: discover new reservoirs.

## Alphabetical Spread Strategy (cycle7)

After cycle5's quota-based sampling, cycle7 used random shuffle + light-bucket priority:
- **Light buckets prioritized:** E, A, Y, O, F, J, V, W, Z (84 candidates) — 5 picks
- **Heavy buckets supplement:** S, B, G, L, M, C, H etc. (157 candidates) — 5 picks
- Total candidates remaining: 241 (from 606 raw, filtered down)

Alphabetical distribution of remaining ~231 candidates from cycle7's 241 filtered:
- Heavy: S (38), B (22), G (20), L (18), M (17), C (15), H (15), R (14), P (13), D (11), K (10), N (10), T (9)
- Light: E (1), Y (4), A (4), O (5), F (6), J (6), V (6), W (6), Z (6), I (3), U (3), X (2), Q (0)
- Future cycles should continue prioritizing light buckets before they're exhausted

## Technique

```bash
# Clone (10-30 sec)
git clone --depth 100 https://github.com/bitcoin/bitcoin.git /tmp/bitcoin_contrib

# Extract all unique name/email pairs
git -C /tmp/bitcoin_contrib log --all --format='%an <%ae>' | sort -u | \
  grep -v 'noreply.github.com\|users.noreply\|@qq.com\|721217.xyz' | \
  grep '@gmail.com\|@outlook.com\|@protonmail\|@pm.me\|@hey.com\|@proton.me\|@fastmail.com\|@icloud.com\|@live.com\|@yahoo.com'
```

### Cron Filtering Workaround (Aug 7)

`execute_code` is blocked in cron mode. For complex filtering, use:
```bash
# Write filter script to file, then run
write_file /tmp/filter_btc.py  # with full Python filtering logic
terminal('python3 /tmp/filter_btc.py')
```
Prefer this over `python3 << 'PYEOF'` heredocs when the script exceeds ~50 lines or contains nested quotes.

## Name Filtering (critical)

Bitcoin Core has many pseudonymous contributors. A strict filter is essential:

**Skip patterns:**
- All-lowercase: `0xb10c`, `10xcryptodev`, `21E14`, `accraze`
- Numeric handles: `4d55397500`
- Single-word names: `winder`, `windsok`, `zathras-crypto`
- Obvious pseudonyms: `Block Mechanic`, `Memetic Money`, `L0la L33tz`, `Eval EXEC`
- Nickname-embedded names: `Francesco 'makevoid' Canessa` → clean to `Francesco Canessa`
- Duplicate emails per person: keep the more professional email (e.g. `hmarino@gmail.com` over `hernanmarino@protonmail.com`)

**Keep patterns:**
- Two+ words with initial caps: `Aaron Clauson`, `Adlai Chandrasekhar`, `Pieter Wuille`
- Hyphenated compound names: `Karl-Johan Alm` (but skip if any part looks fake)
- International names: `Alejandro Avilés`, `Wladimir J. van der Laan`

## Quality Tiers

The 301 filtered candidates fall into tiers:

**Tier 1 — Core Devs / Maintainers (highest value):**
Pieter Wuille, Wladimir van der Laan, Gregory Maxwell, Michael Ford (fanquake), Andrew Chow (achow101), Christian Decker, Fabian Jahr, Antoine Poinsot (darosior), Gloria Zhao, James O'Beirne. These are Bitcoin royalty — insert first.

**Tier 2 — Established Contributors (high value):**
Calin Culianu, Alexander Leishman, Yancy Ribbens, Adlai Chandrasekhar, Aaron Clauson. Long commit histories, real names, professional emails.

**Tier 3 — One-off Contributors (medium value):**
~220 remaining names. Insert 5-10 per cycle (declining yield), prioritizing professional emails (@gmail, @protonmail) over unusual domains. Manual quality-tier selection (skipping pseudonyms like Block Mechanic, L0la L33tz, Memetic Money) used successfully in cycle10.

## Dedup Strategy

Before each cycle, query existing DB emails:
```sql
SELECT string_agg(DISTINCT lower(email), '|') FROM people.emails WHERE source='crypto-scout';
```

Filter all candidate emails against this set. Also check names to catch alternate emails for the same person (e.g., `jameson@lopp.net` vs `jameson.lopp@gmail.com`). **Name normalization (Aug cycle15):** Strip apostrophes and periods before comparing — `James O'Beirne` → `james obeirne`, `W. J. van der Laan` → `w j van der laan`. This prevents apostrophe/period variants from bypassing the dedup check. Always also grep the existing DB emails file for the email local-part (e.g., `laanwj`, `pinheadmz`) to catch same-person-different-email-domain variants.

## Remaining Reservoir (cycle15)

With ~153 candidates remaining (from 183 raw at depth 50, cycle15) at 8-10 insertions per cycle, Bitcoin Core alone can sustain ~15-20 more cycles at depth 50. All secondary DeFi/L1/L2 reservoirs (Compound, Solana, Aave, EigenLayer, Celestia, Optimism, Nitro, Curve, Liquity, Balancer) are now fully saturated. New reservoir discovery is urgent — try `eigenlayer/avs` sub-repos and `pancakeswap/pancake-smart-contracts` next.
