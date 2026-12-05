# GitHub Users API — Handle-to-Real-Name Resolution

## When to Use

When `.patch` + `.atom` bypass or commits-API harvesting encounters git commit
author names that are single-token handles (e.g. `philipodonnell`, `sbauwow`)
or project-as-author artifacts (e.g. `Goyal Group`, `Pasha Capital`), and the
email local-part is a single concatenated word (no dots/underscores/camelCase),
so `recover_name_from_email` in `drain_netnew_reserves.py` cannot split it.

## Why It Works

The Atom feed (`github.com/OWNER/REPO/commits.atom`) embeds the GitHub username
in every `<entry><author><name>` field. The Users API (`GET /users/{username}`)
returns the profile `name` field — the real name the developer entered in their
GitHub profile settings.

**Example (Aug 29, 2026):** The commit author `Goyal Group <gauravpoddar80@gmail.com>`
on `Gaurav06Poddar/options-pricing-suite` had an unrecoverable handle-only name.
Looking up `Gaurav06Poddar` via the Users API returned `name: "Gaurav Poddar"` —
the email local-part `gauravpoddar80` confirmed the match (local-part prefix "gauravpoddar").

## API Cost

| Endpoint | Quota (unauthenticated) | Notes |
|----------|------------------------|-------|
| `GET /users/{username}` | 60/hr (shared core) | 1 request per unique username |
| Search API | 10/min (separate) | Use for repo discovery, not user lookup |

**Budgeting:** Allocate ~40 of the 60 core requests for user lookups across a
harvest cycle. Check `GET /rate_limit` before starting. When exhausted, fall
back to `patch_atom_harvest.py` without the resolution step (handle-only names
will be skipped by `normalize_name`).

## Implementation Pattern

### 1. Parse Atom feed for (username, sha) pairs

```python
atom_html = web_get(f"https://github.com/{owner_repo}/commits.atom")
entries = re.findall(
    r'<entry>.*?<author>\s*<name>([^<]+)</name>.*?commit/([a-f0-9]{40})',
    atom_html, re.DOTALL
)
# entries = [(username, sha), ...]
```

### 2. Look up username when git name is handle-only

```python
from email.header import decode_header, make_header

def resolve_handle_via_api(username, timeout=12):
    """Resolve a GitHub username to the profile name via Users API.
    Returns the real name string, or None if unavailable/blocked."""
    url = f"https://api.github.com/users/{username}"
    try:
        result = subprocess.run(
            ["curl", "-s", "--max-time", str(timeout),
             "-H", "Accept: application/vnd.github+json", url],
            capture_output=True, text=True, timeout=timeout + 5
        )
        data = json.loads(result.stdout.strip())
        if isinstance(data, dict) and data.get('name'):
            return data['name']
    except Exception:
        pass
    return None
```

### 3. Integration in `extract_authors_from_patch`

When `D.normalize_name(git_name, email)` returns `None` (name rejected) AND
`" " not in git_name` (handle-only), resolve via API:

```python
norm = D.normalize_name(git_name, email)
if norm is None and " " not in git_name:
    real_name = resolve_handle_via_api(username)
    if real_name and " " in real_name:
        norm = D.normalize_name(real_name, email)
    if norm is None:
        # Fallback: email local-part recovery
        rec = D.recover_name_from_email(git_name, email)
        if rec != git_name:
            norm = D.normalize_name(rec, email)
    if norm is None:
        continue  # unresolvable, skip
```

## Validation

Always verify the recovered name matches the email local-part prefix:

```python
# Gaurav Poddar + gauravpoddar80@gmail.com -> "gaurav" matches "Gaurav" ✓
# Do NOT accept mismatches (could be a different person with same username)
```

## Related References

- `references/oct28-2026-cron-learnings.md` — Name Recovery Protocol (updated)
- `references/session-learnings-aug28-2026.md` — validation standards
- `scripts/drain_netnew_reserves.py` — `resolve_handle_via_api()` utility
- `scripts/patch_atom_harvest.py` — `extract_authors_from_patch()` integration
