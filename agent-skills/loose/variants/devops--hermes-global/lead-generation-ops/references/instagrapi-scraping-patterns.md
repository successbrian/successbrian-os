# Instagrapi Scraping Patterns

## Quick Reference

### Auth & Session

```python
from instagrapi import Client

# First-time login
cl = Client()
cl.delay_range = [1, 3]  # essential — avoids rate limits
cl.login(USER, PASS)
cl.dump_settings("session.json")  # save for reuse

# Subsequent runs (reuse session — avoids re-auth throttle)
cl = Client()
cl.load_settings("session.json")
cl.login(USER, PASS)  # reuses cookies, no new login HTTP call

# Verify auth
print(f"Logged in as @{cl.username} (pk={cl.user_id})")
```

### Scraping

```python
# Get user_id from username (needed for all follower queries)
uid = cl.user_id_from_username("sipology")

# Get full user info (slow, rate-limited — one API call)
user = cl.user_info(uid)
# Attributes: pk, username, full_name, biography, follower_count,
#   following_count, media_count, is_private, is_business,
#   business_category_name, external_url, profile_pic_url, is_verified

# Get followers — returns DICT of UserShort (NOT full User objects)
followers = cl.user_followers(uid, amount=500)
# followers is dict[str, UserShort] - keys are PK strings
# UserShort has: pk, username, full_name, is_private, profile_pic_url, is_verified
# UserShort does NOT have: biography, follower_count, following_count, media_count

# Get following (who an account follows)
following = cl.user_following(uid, amount=100)

# Search users by keyword
results = cl.search_users("Sipology distributor")

# Get full profile for a short profile
full = cl.user_info(str(short_user.pk))
```

### UserShort vs User — Critical Distinction

`cl.user_followers()` returns `UserShort` objects. They have LIMITED fields:
- pk, username, full_name, is_private, profile_pic_url, is_verified

For bio, follower_count, etc., call `cl.user_info(str(pk))` separately.
Each `user_info()` call is expensive (rate-limited). Only call it for profiles
that pass a keyword/username filter.

**Pattern for selective enrichment:**
```python
followers = cl.user_followers(uid, amount=2000)
enriched = []
for pk_str, short in followers.items():
    # Quick filter on username + full_name before expensive user_info call
    text = f"{short.username} {short.full_name}".lower()
    if any(kw in text for kw in ["sipolog", "distributor", "health", "wellness"]):
        full = cl.user_info(pk_str)
        if full.biography and any(kw in full.biography.lower() for kw in ["sipolog", "distributor"]):
            enriched.append(full)
    # Sleep between user_info calls
    time.sleep(random.uniform(1, 3))
```

### Login Errors & Recovery

| Error | Cause | Fix |
|-------|-------|-----|
| "Bad credentials" | Wrong password | Check .env file |
| Login block (challenge required) | Too many rapid logins | Wait 5-10 min, use fresh IP |
| `json.decoder.JSONDecodeError` | Instagram returned non-JSON (likely challenge page) | Wait, rotate IP, use session file |
| "Login required" on operations | Session expired | Re-login, save new session file |

### Rate Limit Mitigation

```python
cl = Client()
cl.delay_range = [1, 3]  # 1-3 second random delay between requests
```

- Scrape in batches of 500-2000 followers
- Between batches: sleep 15-60 seconds
- If `user_followers()` returns empty dict: wait 60-120s (rate-limited)
- Never set `delay_range` below [1, 3] — faster triggers blocks
- For accounts with 18K+ followers, expect ~1-3 minutes per 500 followers

### Known Issues (June 2026)

- **Instaloader 4.15.1 CLI `--password` is broken** — returns "Unexpected null login result"
- **instagrapi 2.4.4** handles current Instagram login correctly
- Session file approach (`dump_settings` / `load_settings`) is reliable across restarts
- Max ~200-500 followers per `user_followers()` call (instagrapi handles pagination)
