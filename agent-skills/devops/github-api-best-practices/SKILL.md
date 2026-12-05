---
name: github-api-best-practices
description: "GitHub API prospecting best practices."
version: 1.0.0
author: Altair / SuccessBrianOS
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# GitHub API Best Practices for Prospecting

## Philosophy

When using GitHub API for lead generation, several recurring issues can reduce yield and waste time. This skill captures proven techniques to maximize results from GitHub-based prospecting.

## Core Techniques

### 1. Handling GitHub API JSON Responses
GitHub API responses sometimes contain control characters that break standard JSON parsing.

**Problem:** Raw API responses may include `\x00-\x1f\x7f` control characters causing JSON parse errors.

**Solution:** Clean responses before parsing:
```python
import re
import json

def safe_github_json(raw_response):
    cleaned = re.sub(r'[\x00-\x1f\x7f]+', ' ', raw_response)
    return json.loads(cleaned)
```

**When to Apply:** Always when processing raw GitHub API responses from `curl` or direct HTTP calls.

### 2. Resolving Real Names from Handle-Only Accounts
Many developer accounts use handles (e.g., "zolanikgosi") instead of real names in git config.

**Problem:** Git author name may be a handle with no real-world counterpart.

**Solution:** Use GitHub Users API to get profile name:
```bash
curl -sS -H 'Accept: application/vnd.github+json' 'https://api.github.com/users/<handle>'
```
Extract the `name` field from the response. If available and contains 2+ word parts, use it.

**Fallback Strategy:** 
1. Try git author name (if not handle-only)
2. Try Users API name
3. Try email local-part parsing (with cautions)
4. Skip if no valid 2+ char first+last name found

### 3. Today-Window Productivity
Contrary to assumptions, the "today-only" window (`created:>YESTERDAY_BEFORE_YESTERDAY`) often remains productive even after multiple sibling runs.

**Insight:** Sibling processes may miss repos due to:
- API rate limiting and retry delays
- Different search term ordering
- Concurrent modification during the window

**Recommendation:** Always run today-window queries as part of your prospecting cycle, expecting 3-8 fresh prospects even after several runs.

### 4. Email Validation and Sourcing
Not all commit emails are valid prospects.

**Valid Emails:**
- Personal/professional domains (gmail.com, company domains, educational institutions)
- Real name patterns in local-part (first.last, firstinitiallastname, etc.)
- 2+ chars in both first and last name inference

**Invalid Emails (Skip):**
- noreply@*, users.noreply.github.com
- @localhost, @example.com, @test.com
- Generic roles (support@, info@, admin@, contact@)
- Emails with numbers-only local-parts (unless part of known pattern like student IDs with verified real name)

### 5. Name Inference Patterns
When inferring names from email local-parts or handles:

**South African:** Institutional emails like STXXXXXX@imconnect.edu.za often pair with real names from Users API (e.g., Zolani Makuva)

**Uzbek:** Given name + surname (patronymic) kept together (e.g., Miraziz Erkinaliyev)

**Persian:** Often surname-first in email (e.g., sobhan.asadi2021@gmail.com → Sobhan Asadi)

**Indian:** Common patterns like firstname.lastname@gmail.com or firstinitiallastname@gmail.com

**Western:** Standard firstname.lastname@gmail.com

### 6. Deduplication Protocol
Before inserting any prospect:

1. **Email Check:** `SELECT 1 FROM people.emails WHERE lower(email)=lower('<email>') LIMIT 1;`
   - If exists, skip (don't re-check name)
2. **Name Check:** Only if email is new, check for exact name+source match
   - `SELECT id FROM people.people WHERE first_name='<Fn>' AND last_name='<Ln>' AND source='<source>' LIMIT 1;`

**Note:** Email is the primary deduplication key; name collisions are common and expected.

### 7. Repo Selection Criteria
Not all forex-related repos yield quality prospects.

**Keep Repos With:**
- Clear forex/trading description or name
- Recent activity (within language-appropriate timeframe)
- Non-fork status (usually)
- Stars > 0 OR recent commits (indicates activity)

**Skip Repos:**
- Obvious spam/fake luxury goods (common on xau/xauusd terms)
- Template repositories (multiple similar repos from same user)
- Company/organization accounts (look for real person indicators)
- Crypto/stock bots mislabeled as forex (verify repo content)
- Student/hackathon-contribution repos — the #1 contaminant in any `<vertical> management
  system` search. Skip when repo `topics` contain gssoc/ssoc/swoc/kwoc/dwoc/jwoc/hackathon/
  girlscript/hacktoberfest/gsoc/codepeak, or the description matches college/university/
  final-year/capstone/class-project/bootcamp. Check `topics` from the repo object BEFORE
  trusting a repo that "looks like a real product" — a repo with stars >> committer yield
  (e.g. ★29 but 70 committers) is a hackathon smell; real owner-operator repos have 1-5
  committers.

### Cross-DB Routing for Knowledge Writes (CRITICAL)

**`public.second_brain` and `public.knowledge_bridge` are in the `altair` DATABASE, NOT `people_unified`.**

| Table | Database | Connection |
|-------|----------|------------|
| `public.second_brain` | **altair** | `psql -h /var/run/postgresql -U successbrian -d altair` |
| `public.knowledge_bridge` | **altair** | same |
| `public.brian_decisions` | **altair** | same |
| `people.people` / `people.emails` | **people_unified** | `psql -h 127.0.0.1 -U successbrian -d people_unified` |

Writing KB/second_brain entries to `people_unified` will fail or create rows in the wrong DB. ALWAYS connect to `altair` for knowledge table writes.

### Rate Limits

When doing repo-discovery sweeps against the GitHub API, know the two
separate budgets so a batch doesn't 403 mid-run:

**Authenticated (via `gh auth login` or GITHUB_TOKEN env):**
- **Search API** (`/search/repositories`, `/search/commits`): **30 requests/minute**.
  Space calls 2.5s+ apart. Use `gh api` instead of `urllib` when token present — it handles auth automatically.
- **Core API** (`/users/{x}`, `/repos/{x}`): **5000 requests/hour**.

**Unauthenticated:**
- **Search API**: **10 requests/minute**.
- **Core API**: **60 requests/hour** — spend these sparingly.

**CRITICAL (Sep 19 2026+):** `/search/commits` now REQUIRES search text in the query. `author:handle` alone → 422 "Validation Failed: Search text is required". Fix: `author:handle+commit` with URL encoding (`urllib.parse.quote_plus`). This is the most common current failure mode — 422 means add search text, not a different bug.

**Detect limits via** `HTTP 403` with `X-RateLimit-Remaining: 0` header, not by
assuming a hard failure; the body is just a JSON error. **Check BOTH `resources.core` AND `resources.search`** in rate_limit response — separate budgets.

### 9. Source-First Competitive/Landscape Discovery (`gh search repos`)
When `web_search` returns noise (e.g. "background agents" → wallpaper sites), go
source-first with the GitHub CLI — real repos with real star counts, a genuine adoption
signal that web snippets don't give you:
```bash
gh search repos "<term>" --sort stars --limit 8 --json fullName,stargazersCount,description \
  | python3 -c "import sys,json; [print(f\"{r['fullName']}  ★{r['stargazersCount']}  {(r['description'] or '')[:90]}\") for r in json.load(sys.stdin)]"
```
Best terms for agent/automation competitive research: "background agent", "async agent",
"agent inbox", "autonomous agent", "agent delegation". Use it for any "who else is
building X / how does Y compare" question. Worked Sep 16 2026 to map the "background
agents" landscape (see `ai-agent-landscape` → `references/background-agents-landscape-sep2026.md`).

## 10. Email–Author Name Correlation (Sept 2026)

**Added:** Sep 20 2026 session — 2 cases of email local-part surname NOT matching commit author name (see `references/ai-scout-sep20-email-name-mismatch.md`).


When extracting emails from GitHub commit search results, the git author name
and the email local part may belong to **different people**. This is the #1
source of garbage leads from topic-based commit search.

**Pattern:** Email local part contains a surname different from the commit
author's name. Examples from the Sep 20 2026 ai-scout cycle:

| Commit Author | Email | Verdict |
|---|---|---|
| `misbah ur rehman` | `misbahkhokhar4988@gmail.com` | ❌ DIFFERENT PERSON — email surname "khokhar" ≠ author "rehman" |
| `ManikhantaPraphul Samavedam` | `prapsama@amazon.com` | ⚠️ UNVERIFIED — corporate email, cannot confirm same person |

**Rule:** If the email local part contains a surname that does NOT plausibly
match ANY token in the commit author name, **reject the lead**. The email
belongs to a different git user whose name happened to appear in the same repo
history.

Rejection heuristic: extract surname candidates from email local-part (split on
`.`, `_`, `-`, numbers). If none of them appear in the author name tokens, skip
the lead.

**Do NOT insert** even if the email passes domain validation — a valid email
from a different person creates a misleading prospect record.

## Session Reference
See `references/session-2026-08-26-today-window.md` for a detailed walkthrough of applying these techniques to yield 6 fresh forex prospects on Aug 26, 2026.
See `references/ai-scout-sep20-email-name-mismatch.md` for the full ai-scout Sep 20 cycle data with correlation examples.

## Quality Signals
- Prospects show forex/trading-related repo activity (chart editors, bots, calculators)
- Personal/professional emails (no generic noreply or role addresses)
- Real names verified via multiple sources (git author, Users API, email local-part)
- Tags: {forex, trading, developer} applied consistently