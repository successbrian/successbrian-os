# Holehe & Maigret 24/7 Daemons

## Architecture

Both daemons follow the same pattern:
1. Query `people_unified` for unchecked people with emails
2. Run the tool on one email/username at a time
3. Store results in `people.social_profiles`
4. Mark `holehe_checked`/`maigret_checked` in `people.extra_data`
5. Save cursor, sleep 1-2s, repeat

## Daemon Scripts

Both live at `/home/successbrian/.hermes/profiles/altair/scripts/`:

- `holehe_discovery.py` — checks emails via holehe, stores found services
- `maigret_discovery.py` — generates usernames from email prefixes, checks via maigret, stores social profiles

Zero-specific variants at the same path with `_zero` suffix — these connect via Tailscale (`psql -h 100.118.53.47`).

## Key Parameters

| Parameter | holehe | maigret |
|-----------|--------|---------|
| Check rate | ~1 email / 12s | ~1 person / 15s |
| Sites checked | 121 | 50 (--top-sites 50) |
| Data per check | ~500 KB | ~250 KB |
| Output mode | Text parse | --json simple -fo /tmp/maigret_out |
| Cursor file | /tmp/holehe_cursor.txt | /tmp/maigret_cursor.txt |

## Maigret JSON Output

Maigret writes to `report_{username}_simple.json` in the output directory. Parsing:

```python
with open(f"/tmp/maigret_out/report_{username}_simple.json") as f:
    data = json.load(f)
for site_name, site_info in data.items():
    if isinstance(site_info, dict):
        status = site_info.get('status')
        url = site_info.get('url_user', '')
        if status and status != 'not_found' and url:
            # Found a profile
            uname = url.rstrip('/').split('/')[-1]
            if '?' in uname:
                uname = uname.split('?')[0]
```

## Starting

```bash
# Alpha
python3 holehe_discovery.py >> /tmp/holehe_discovery.log 2>&1 &
python3 maigret_discovery.py >> /tmp/maigret_discovery.log 2>&1 &

# Zero (via SSH)
ssh root@100.118.196.66
cd /root
nohup python3 holehe_discovery_zero.py >> /tmp/holehe_zero.log 2>&1 &
nohup python3 maigret_discovery_zero.py >> /tmp/maigret_zero.log 2>&1 &
```

## Social_profiles Table

```sql
CREATE TABLE people.social_profiles (
    id SERIAL PRIMARY KEY,
    person_id INTEGER REFERENCES people.people(id),
    platform TEXT,
    handle TEXT,
    profile_url TEXT,
    source TEXT  -- 'holehe', 'maigret', 'searxng', etc.
);
```

## Cursor Recovery

If a daemon dies, check the cursor file to see where it left off. Cursor = the last `people.people.id` processed. The daemon resumes from cursor+1 on restart.
