---
name: github-repo-prospecting
description: "Three-pass GitHub SMB repo mining for prospect discovery."
version: 1.0.0
author: Altair / SuccessBrianOS
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# GitHub Repo Mining — Prospect Discovery

> **Trigger:** Social platforms blocked (Reddit 403, Twitter 401) and HN sources saturated. GitHub SMB repo mining is the primary viable prospect pipeline.

## Three-Pass Strategy (Empirical — Sep 20, 2026)

| Pass | Scope | Noreply Filter | Yield |
|------|-------|----------------|-------|
| 1. Broad | GitHub search, size:<500, stars:<500, pushed:>Aug2026 | ❌ Included | 1 net-new |
| 2. Vertical | Business tools, CRM, invoicing, POS | ❌ Included | 2 net-new |
| 3. Targeted | Grafana, InvenTree, Firefly-III, Jitsi, etc. | **✅ Exclude** | **10 net-new** |

**Critical:** Noreply filtering is the yield multiplier. Pass 1-2 included `@users.noreply.github.com` placeholders which inflated dedup counts and wasted API budget.

## Name Validation Rules (From Email Local-Part)

When commit author names are single-token usernames:

1. Split local-part on `[._-]` → parts
2. Keep: `len >= 2 AND isalpha()`
3. ≥2 parts → `First Last` (capitalized)
4. 1 part → **REJECT** (likely username)
5. Reject last names: `["Me", "User", "Dev", "Admin", "Unknown", "Test", "Bot"]`

> **Sep 20 Case:** `icemellow-me@users.noreply.github.com` → parsed "Icemellow Me" → REJECTED (last = "Me").

## High-Yield Repo Categories (Verified Sep 2026)

| Category | Example Repos | Notes |
|----------|---------------|-------|
| Observability | `grafana/grafana` (8 prospects) | Corporate emails |
| BI | `metabase/metabase`, `superset/apache-superset` | High commit volume |
| Accounting | `firefly-iii/firefly-iii`, `actualbudget/actual` | SMB-focused |
| Communication | `jitsi/jitsi` | |
| CRM | `espocrm/espocrm` | |
| Automation | `n8n-io/n8n` | |

## GitHub API Patterns (Cron-Safe)

```bash
# Commits API (no auth, 5 req/min, 60/hr core)
curl -s -H "Accept: application/vnd.github.v3+json" \
  "https://api.github.com/repos/{owner}/{repo}/commits?per_page=50"

# Search repos (rate limited: 10 req/min, 60/hr search)
curl -s -H "Accept: application/vnd.github.v3+json" \
  "https://api.github.com/search/repositories?q=small+business+tool+language:python+fork:false+size:<500+pushed:>2026-08-01&sort=pushed&order=desc&per_page=10"
```

**Rate limit guard:** Sleep 1s between repo calls, 0.5s between search queries. Check limits via `https://api.github.com/rate_limit`.

## DB Insertion Pattern (psql subprocess — cron safe)

```python
# 1. Insert person
psql -c "INSERT INTO people.people (first_name,last_name,source,tags,status) VALUES ('Fn','Ln','credit-scout',ARRAY['business_credit'],'new')"

# 2. Get PID (separate SELECT — avoids RETURNING command-tag pitfall)
psql -t -A -c "SELECT id FROM people.people WHERE first_name='Fn' AND last_name='Ln' AND source='credit-scout' ORDER BY id DESC LIMIT 1"

# 3. Insert email (ON CONFLICT DO NOTHING)
psql -c "INSERT INTO people.emails (person_id,email,source) VALUES (PID,'email','credit-scout') ON CONFLICT DO NOTHING"
```

## Pitfalls & Fixes

| Pitfall | Fix |
|---------|-----|
| Noreply emails inflate dedup | Filter `email.endswith('@users.noreply.github.com')` |
| Username names slip through | Reject last names in `["Me","User","Dev","Admin","Unknown","Test","Bot"]` |
| psql RETURNING command tag on 2nd line | Use separate SELECT for PID |
| 9/15 SMB repos 404 on clone | Verify repo existence via API first |
| HN about-field names are garbage | Never use — parse from email local-part only |

## References

- `references/sep20-2026-three-pass-cycle.md` — Full Sep 20 cycle transcript with metrics

## Related Skills

- `business-credit-scout` (user-owned umbrella — BC Scout cycle orchestration)
- `hn-prospecting-pipeline` (user-owned — HN→GitHub fallback pattern)
- `github-commit-email-extraction` (user-owned — commit email techniques)