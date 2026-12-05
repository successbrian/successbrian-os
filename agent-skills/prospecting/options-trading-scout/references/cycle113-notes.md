# Cycle 113 — Aug 30 2026

## Summary
- **Repos discovered:** 47 (via GitHub Search API, 10 queries × 1 page)
- **Repos deep-cloned:** 39 (filtered out 8 already-harvested)
- **Candidates harvested:** 64 (after `is_valid_email` + `normalize_name` + `is_repo_relevant` filters)
- **Fresh (not in DB):** 23 (64 raw → 41 already in DB via email dedup)
- **New people inserted:** 18 (IDs 281009983–281009997, 281010015–2810017)
- **Secondary emails merged:** 2 (Brandon Behring, Minhyun Yoo — same-person cross-email dedup)
- **DB count:** 2,686 → 2,704

## GitHub API URL Encoding Bug (Aug 30 2026)

### Symptom
`subprocess.run(["curl", "-s", "-H", "Accept: ...", url])` where `url` contains unencoded
spaces (e.g., `q=options trading language:rust`) fails silently:
- `result.returncode != 0` (curl exits non-zero on malformed URL)
- `result.stderr` is empty (curl -s suppresses errors)
- Output: `"[!] curl failed: "` — no diagnostic info

### Root Cause
When `subprocess.run` is called with a **list** (not a string), each element is passed as a
separate argv token. The URL string `https://api.github.com/search/repositories?q=options trading language:rust`
is passed as a single argument to curl, but curl does NOT URL-encode it. The unencoded spaces
cause curl to interpret the URL incorrectly — it may truncate at the space or return an error
that `-s` suppresses.

### Fix
Use `urllib.parse.urlencode()` + `urllib.request.urlopen()`:

```python
import urllib.request, urllib.parse

params = urllib.parse.urlencode({"q": query, "page": page, "per_page": per_page})
url = f"https://api.github.com/search/repositories?{params}"
req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "options-scout-cron"})
with urllib.request.urlopen(req, timeout=15) as resp:
    data = json.loads(resp.read().decode())
```

`urlencode` converts `options trading language:rust stars:>10` to `options+trading+language%3Arust+stars%3A%3E10`
automatically. `urllib.request` also raises `HTTPError` on 403s instead of silently returning empty output.

## Rate-Limit-Aware Search
- GitHub search API quota observed at 10/10 per minute
- Used 1 page per query (30 repos/query) × 10 queries = 10 API calls
- Hit rate limit on the 11th query (ibkr options python) — handled gracefully by HTTPError catch
- Deep clone (API-free) then harvested all 39 new repos without further API calls

## High-Yield Non-Python Repos (Clone Results)
| Repo | Stars | Authors | Candidates |
|------|-------|---------|------------|
| je-suis-tm/quant-trading | 10,653 | 859 | 1 (Kaike Ping, addspop@gmail.com) |
| Lumiwealth/lumibot | 2,013 | 5,884 | 27 (highest yield single repo) |
| VarunS2002/Python-NSE-Option-Chain-Analyzer | 656 | 161 | 1 (Yogesh Jagota, justjammin@jagotagroup.com) |
| randomwalkhan/Short-Term-Reversal-Strategy | 257 | 37,199 | 1 (Xiaotian Han, hankshan@g.ucla.edu) |
| joaquinbejar/OptionStratLib | 244 | 2,328 | 3 (Joaquin Bejar, Marcin Szymanski, Ravi Nagabhyru) |
| ChipaDevTeam/BinaryOptionsTools-v2 | 119 | 940 | 2 |
| felixkylo82/options-pricing | 77 | 38 | 2 (Felix LO, Felix Kui-Yip LO) |
| OptionsnPython/Option-strategies-backtesting-in-Python | 177 | 5 | 1 (Anjana Gupta, optionsnpython@gmail.com) |
| ymh1989/CUDA_MC | 11 | 46 | 2 (Minhyun Yoo — both emails) |

## Data Quality Issues
- **Vikram Lodhi** (kingofknights/Greeks): git author "Lodhi, Vikram" → first_name="Lodhi," (comma included).
  Also committed as "King of Knights" → separate person row (same email domain gmail.com, different local-part).
  Same person, split into 2 rows. `barco.com` corporate domain not in BLOCKED_DOMAINS — should be added.
- **Felix LO / Felix Kui-Yip LO**: email `kuiyipl@acm.org` + `felixkylo82@gmail.com`. Different name keys
  ("felix lo" vs "felix kui-yip lo") → 2 separate rows. Email-local-part recovery would catch this
  in a future enhancement.
```

