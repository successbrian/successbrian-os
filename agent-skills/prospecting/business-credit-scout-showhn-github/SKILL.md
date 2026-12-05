---
name: business-credit-scout-showhn-github
description: "Show HN founders → GitHub commit email extraction."
version: 1.0.0
author: Altair / SuccessBrianOS
related_skills: [business-credit-scout, github-commit-email-extraction]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Show HN + GitHub Commit Email Extraction

> **Use when Reddit/Twitter are blocked and HN comment email-phrase search is saturated.**
> Finds founder/entrepreneur emails by discovering Show HN story authors, then
> extracting their real names + public commit emails from GitHub commit history.

## When to Use

- HN comment email-phrase searches (`"my email is"`, `"reach me at"`) return
  mostly already-in-DB emails (saturation at 7.9k+ credit-scout rows)
- Reddit returns 403, Twitter returns 401 (no bearer token available)
- You need founder-tier prospects (real names, startup context)

## Workflow

### Phase 1: Discover founder authors via Show HN stories

```python
import requests
HN_API = "https://hn.algolia.com/api/v1/search"
# Search Show HN stories in founder/business/startup/saas/funding/indie topics
queries = [
    '"show hn" founder', '"show hn" bootstrapped', '"show hn" solo',
    '"show hn" business', '"show hn" startup', '"show hn" saas',
    '"show hn" funding', '"show hn" indie',
]
for q in queries:
    r = requests.get(HN_API, params={
        'query': q, 'tags': 'story', 'hitsPerPage': 25,
        'numericFilters': 'created_at_i>1700000000'  # Aug 2024–present
    }, timeout=15)
    for story in r.json().get('hits', []):
        author = story.get('author', '')
        title = story.get('title', '')
        url = story.get('story_url') or story.get('url', '')
        # author = HN username of the founder
        # title = "Show HN: <Product> – <Description>"
        # url = founder's product website
```

**Why Show HN stories?** Story authors ARE the founders. Unlike comment
search (which finds anyone offering their email), Show HN specifically
attracts founders showcasing their products.

### Phase 2: Extract name + email from GitHub commits

The key insight: when an HN founder's username happens to also be their
GitHub username, `search/commits?q=author:USERNAME` returns their git
commit author name + public email.

```python
def get_github_commit_email(hn_author):
    """Returns (real_name, email) or (None, None)."""
    try:
        r = requests.get('https://api.github.com/search/commits',
            headers={'User-Agent': 'BS-OS-CreditScout/1.0',
                     'Accept': 'application/vnd.github.cloak-preview'},
            params={'q': f'author:{hn_author}', 'per_page': 10}, timeout=12)
        if r.status_code == 403:
            return None, None, True  # rate-limited
        if r.status_code != 200:
            return None, None, False
        for item in r.json().get('items', []):
            c = item.get('commit', {}).get('author', {})
            email = (c.get('email') or '').lower()
            name = (c.get('name') or '').strip()
            if email and 'noreply' not in email and '@' in email:
                return name, email, False
    except:
        pass
    return None, None, False
```

**Rate limiting:** GitHub search/commits API allows 10 requests/minute
(unauthenticated). Use `time.sleep(7)` between requests.

### Phase 3: Name resolution fallbacks

1. **GitHub commit author name** (highest priority) — e.g., `"Steve Cosman"`
2. **GitHub profile name** via `GET /users/{username}` — core API is
   rate-limited at 60/hr unauthenticated; use sparingly
3. **Email local part parsing** — `firstname.lastname@domain.com` → "Firstname Lastname"
4. **Single-word emails** — use the word as first name, derive last name
   from the domain (e.g., `simon@gurcke.de` → "Simon Gurcke")
5. **HN profile "about" field** via Firebase API for additional name context

### Phase 4: Validate + insert

```python
# Validate email (skip corporate/role-based/bad domains)
# Check if email already exists in people.emails (avoid duplicate persons)
# Insert person: INSERT INTO people.people (first_name, last_name, source, tags, status)
#   VALUES ('Fn', 'Ln', 'credit-scout', ARRAY['business_credit','entrepreneur','founder','show-hn'], 'new')
#   RETURNING id;
# Insert email: INSERT INTO people.emails (person_id, email, source)
#   VALUES (id, 'email', 'credit-scout') ON CONFLICT DO NOTHING;
```

## Pitfalls

1. **GitHub core API rate limit (60/hr):** User profile lookups
   (`GET /users/{username}`) exhaust quickly. Cache results in a dict
   and prefer commit-search (10/min, separate from core limit).
2. **Single-word commit names:** Git author name may be just the HN
   username (e.g., `"Lukaesch"`). Fall back to `parse_email_name()`.
3. **Email-provider surnames:** Git config set to name like `"Gmail"`
   → reject as surname. Add to bad_surnames set.
4. **noreply emails:** Skip `ID+USERNAME@users.noreply.github.com`.
5. **Duplicate persons:** Check `people.emails` before inserting person.
6. **Table locks:** Fresh `status='new'` rows are picked up by the
   enrichment pipeline immediately. DELETE operations may timeout.
   Use UPDATE instead, or wait for processing.

## Aug 2026 Cycle Results

- **15 prospects inserted** from 25 founder authors checked
- 1 from HN comment search, 14 from Show HN + GitHub commits
- All have real names, valid emails, founder/entrepreneur tags
- Enrichment pipeline picked up several rows (status → 'enriched')

## References

- HN Algolia: `https://hn.algolia.com/api/v1/search`
- HN Firebase: `https://hacker-news.firebaseio.com/v0/user/{username}.json`
- GitHub commits: `https://api.github.com/search/commits?q=author:{username}`
- GitHub users: `https://api.github.com/users/{username}`
