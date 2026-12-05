# Crypto Scout Session — Sep 17, 2026 (Cycle 2)

## Context
All social platforms dead/saturated for crypto prospecting (Reddit=403, Twitter=401, YouTube saturated, HN Algolia empty for crypto). GitHub clone pipeline was the primary method.

## Fresh Repo Clones (when core DeFi repos saturated)
All at `--depth 50`:

| Repo | Raw contacts | Quality leads | Notes |
|------|-------------|---------------|-------|
| rotki/rotki | 4 | 2 | Portfolio tracker — different contributor base |
| trezor/trezor-firmware | 11 | 6 | Hardware wallet — high company email rate |
| hyperledger/besu | 20 | 8 | Enterprise Ethereum — Consensys-heavy |
| OneKeyHQ/app-monorepo | 14 | 2 | Crypto wallet — OneKey team |
| banbox/banbot | 1 | 0 | Low yield |
| lifinance/contracts | 4 | 0 | Low yield |
| smartcontractkit/chainlink (existing) | 23 | 0 | All emails already in DB |

**Total: 17 new prospects** (IDs 290664427–290664537)

## Key Pitfalls Discovered This Session

### Name-based person existence check false positive
`SELECT 1 FROM people.people WHERE first_name=X AND last_name=Y AND source=...` returned matches for all 48 quality leads even though their EMAILS were completely new to `people.emails`. Root cause: `people.people` has no unique constraint on names; a different person with the same name existed under a different email from another source. **Fix**: Always verify EMAIL existence via `people.emails` (indexed), not name existence via `people.people`. When uncertain, attempt INSERT and let ON CONFLICT handle dedup.

### gmail.com over-filtering in custom scripts
A custom filter had `'gmail.com'` in `BAD_EMAIL_DOMAINS`, rejecting ALL Gmail addresses. The `forex-scout` skill correctly notes: **gmail.com is VALID**. Only block specific role patterns (support@, admin@) and generic domains, NOT entire providers.

### DO block parameter substitution with psql -c
`DO $$ ... $$` blocks with `%s` parameters fail via `psql -c` with "syntax error at or near '%'". DO blocks don't accept psql parameter substitution. **Fix**: Use individual INSERT statements with string-formatted values for small batches (<20), or use psycopg2 with parameterized queries for larger ones.

## Platform Statuses (confirmed permanent Sep 17)
- Reddit: DEAD (403)
- Twitter/X: DEAD (401)
- YouTube: SATURATED (~40+ channels checked, 0 net-new)
- HN Algolia: EMPTY for crypto topics
- GitHub Search API: 5/60 remaining (rate-limited)
- **GitHub clone + git log**: ONLY viable method when social platforms are dead

## Proven High-Yield Repos When Core DeFi Is Saturated
1. `smartcontractkit/chainlink` — still highest yield (632 raw at depth 50), but 95%+ DB-hit after repeated runs
2. `hyperledger/besu` — enterprise Ethereum, Consensys employees, fresh contacts when DeFi saturated
3. `trezor/trezor-firmware` — hardware wallet team, company emails (@satoshilabs.com), good for "crypto investor" persona
4. `rotki/rotki` — portfolio tracking, different contributor pool from core DeFi
5. `OneKeyHQ/app-monorepo` — wallet infrastructure, team emails (@onekey.so)