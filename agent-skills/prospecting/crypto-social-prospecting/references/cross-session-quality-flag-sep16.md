# Cross-Session Quality Flag — Sep 16, 2026

## Context
During the Sep 16 crypto-scout cron run (6-repos depth-50 clone: bitcoin/bitcoin, ethereum/go-ethereum, lightningnetwork/lnd, aave/aave-v3-core, Uniswap/v3-core, rotki/rotki), 10 inserts were made. A prior session's clone run (12 repos, `crypto-prospecting-session-sep16-clone.md`) evaluated several of the SAME names and flagged them as low-quality.

## Names Flagged as Pseudonym/Fake in Prior Session (crypto-prospecting-session-sep16-clone.md)
| Name | Inserted in This Run? | DB ID | Quality Assessment |
|------|----------------------|-------|-------------------|
| Somber Night | ✅ YES | 290639006 | FLAGGED as pseudonym. ProtonMail domain is good but name reads as a channel/handle. Flag for review. |
| Shiva Shvvs | ✅ YES | 290639003 | FLAGGED as pseudonym. "Shvvs" unusual as surname. Gmail OK. Flag for review. |
| Shrey Max | ✅ YES | 290639007 | FLAGGED as pseudonym. "Max" as surname is unusual; email local has numbers. Flag for review. |
| Rkrux Connect | ❌ (filtered out pre-insert) | — | Correctly rejected — reads as brand, not person. |
| Eval EXEC | ❌ (filtered out pre-insert) | — | Correctly rejected — clearly test account. |

## Names Rejected for Different Reasons in Prior Session
| Name | This Run | Notes |
|------|----------|-------|
| Max Edwards | ✅ email added to existing person | Rejected as "sketchy domain" (me@maxedwards.me) — but .me is a valid personal domain. Already in DB. |
| Andrew Chow | ✅ email added to existing person | Rejected as "name/email mismatch" (achow101-github@achow101.com) — domain matches name, -github suffix is suspicious but not disqualifying. Already in DB. |

## Key Takeaway
**Clone sessions with different repo sets surface overlapping names.** Quality assessments from one session should be checked against inserts from other sessions. The enrichment pipeline will catch obvious junk, but post-insert quality review is warranted for flagged names.

**Recommendation**: When cross-referencing sessions, use EMAIL as the primary dedup key (not name — same person can have different emails across repos). Flag names that appear in BOTH a "rejected" list AND a "inserted" list for manual quality check.
