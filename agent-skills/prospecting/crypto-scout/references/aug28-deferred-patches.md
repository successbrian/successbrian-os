# Crypto Scout — Aug 28 Deferred Patches (SKILL.md body)

These patches are BLOCKED at the SKILL.md level because the file is 100,385 chars (limit 100K). They should land as soon as someone slims the SKILL.md (recommended: extract "Recent Cycle Log" section to `references/recent-cycles.md` and "Cycle History (1-30)" detail to its own file).

## Patch 1: Critical Operational Learnings (replace top section)
```diff
-# CRITICAL OPERATIONAL LEARNINGS (Aug 26, 2026)
-- **Cross-source deduplication is MANDATORY:** ...
-- **PostgreSQL connection pool exhaustion:** ...
-- **Dedup dump query timeout:** ...
+# CRITICAL OPERATIONAL LEARNINGS
+
+**Aug 28, 2026 — GitHub API is DEAD from this network:** Anon IP `69.180.172.57` returns 403 "API rate limit exceeded" on every call. `gh auth status` shows no token. **Direct `git clone --bare --depth 200` is the only working path** — do not waste a cycle testing the API.
+
+**Aug 28, 2026 — Dedup dump query broken, use IN-clause:** The full-table dump query `SELECT lower(email) FROM people.emails WHERE email IS NOT NULL GROUP BY lower(email);` times out on >2M rows. **Use targeted IN-clause dedup instead:**
+```sql
+SELECT lower(email) FROM people.emails WHERE lower(email) IN ('e1','e2','e3',...);
+SELECT lower(first_name)||' '||lower(last_name) FROM people.people
+WHERE (lower(first_name)='fn' AND lower(last_name)='ln') OR (...);
+```
+Completes in <2s even on the full 2M+ row table.
+
+**Aug 26, 2026 — Cross-source deduplication is MANDATORY:** Check against FULL people.people, not just crypto-scout names, to avoid collisions with FEC donor data, MSV relatives, unified agents, etc.
+
+**Aug 26, 2026 — PostgreSQL connection pool exhaustion:** Terminate idle successbrian connections before starting batch inserts. `pg_terminate_backend(pid) WHERE state='idle' AND query_start < NOW()-INTERVAL '30 seconds'`.
```

## Patch 2: Session References (under "## Philosophy" → "### Session References")
```diff
 See `references/aug26-session.md` for detailed commands, extraction logic, and results from the Aug 26, 2026 crypto-scout run.
 See `references/aug27-github-commits.md` for GitHub commit harvesting run (Aug 27, 2026) — 27 leads from 4 major crypto/DeFi repos.
+See `references/aug28-session.md` for the Aug 28, 2026 run — 9 net-new leads, 7 repos, API confirmed DEAD, IN-clause dedup pattern, single-shot email insert, extra_data provenance, next-cycle repo candidates (solana, osmosis, curve, synthetix, lido, arbitrum, optimism).
```

## Patch 3: DB Insertion Pattern — single-shot variant
```diff
+### Aug 28 Single-Shot Variant (replaces currval pattern)
+The two-step `INSERT ... RETURNING; SELECT id; INSERT emails` pattern is verbose for batch. Use this single-shot form:
+```sql
+INSERT INTO people.emails (person_id, email, source)
+SELECT id, 'email@x.com', 'crypto-scout' FROM people.people
+WHERE first_name='First' AND last_name='Last' AND source='crypto-scout'
+ORDER BY id DESC LIMIT 1
+ON CONFLICT DO NOTHING;
+```
+**Why:** no race between INSERT and SELECT, idempotent, captures the most recent insert (ORDER BY id DESC) so a re-run doesn't accidentally re-attach an old ID.
```

## Patch 4: Proven Repo Query Banks — chainlink retire
```diff
-- **DeFi oracles:** `smartcontractkit/chainlink` (consistent 2-4 new leads per cycle)
+- **DeFi oracles:** ~~`smartcontractkit/chainlink`~~ — **RETIRED Aug 28**: clone fails with "could not read Username" (404/auth required). The chainlink repo moved private/internal. Drop from rotation.
```

## Patch 5: Add new working repos (Aug 28 confirmed)
```diff
+- **Aug 28 confirmed working (7 repos):** `Uniswap/v3-core`, `ethereum/solidity`, `makerdao/dss`, `aave/aave-v3-core`, `compound-finance/compound-protocol` (high dup rate), `cosmos/cosmos-sdk`, `ethereum/go-ethereum`
+- **New candidates for next cycle:** `solana-labs/solana`, `osmosis-labs/osmosis`, `CurveFi/curve-contract`, `Synthetixio/synthetix`, `Lido-Finance/lido-dao`, `ArbitrumOne/nitro`, `optimism/optimism`
```

## Patch 6: extra_data Provenance
```diff
+### Per-Lead Metadata (extra_data)
+Since v1.4 (Aug 28), every inserted lead carries provenance:
+```sql
+extra_data = json_build_object('repo', 'Uniswap/v3-core', 'topic', 'DeFi DEX', 'raw_name', 'Original Git Author')
+```
+Enables downstream analysis ("which repo converts best?") and audit trail when names get re-parsed.
```

## SKILL.md Slimming Recipe
To unblock these patches, extract in this order:
1. "## Recent Cycle Log" (cycle95+ listings) → `references/recent-cycles.md` (saves ~3-5K)
2. Long "## YouTube Channel Mining" section → already in `references/youtube-mining.md` if exists
3. Any large "## Method" block duplicates → consolidate
4. After slimming, re-run the patches above

The full session narrative for Aug 28 is preserved in `references/aug28-session.md` regardless.
