# Screenshot to Leads — Handle Extraction Pipeline

## Overview

Convert Instagram follower/following screenshots into database leads with maigret cross-referencing and UGC creator tagging. Used on Sipology follower screenshots (Jun 12, 2026) — 56 handles from 6 phone screenshots.

## Step 1: OCR the Screenshots

```bash
tesseract /path/to/screenshot.jpg stdout --psm 6
```

For Instagram follower list screenshots (574x1280, typical phone aspect ratio):
- `--psm 6` (uniform block) works well for the scrolling list
- Output format: handle on one line, display name on next, or both on same line separated by whitespace

## Step 2: Extract Handles + Display Names

Instagram following/follower screenshots have a consistent pattern:
- Header: `{N}K Followers {M}K Following` (filter this out)
- List entries: handle then display name (may be on same or adjacent lines)

Pattern from production (56 handles, 6 screenshots):
- Many handles contain dots, underscores (`ugewithkaytelynn`, `kaka.y.matcha`, `_ugewithkatiee_`)
- Display names often truncated with `|` or `...` in the UI (e.g. "Katie | UGC Creator | English...")
- Business accounts have clean names (Longo's, Bloom Nutrition, Second Cup Canada)

## Step 3: Run Maigret for Cross-Platform Discovery

Instagram handles yield **much better** maigret results than YouTube handles (~49% find cross-platform profiles vs ~3% for YouTube).

```python
import subprocess, json
from pathlib import Path

def maigret_handle(handle, timeout=12, top_sites=25):
    r = subprocess.run([
        "maigret", "--json", "simple",
        "--timeout", str(timeout),
        "--top-sites", str(top_sites),
        handle
    ], capture_output=True, text=True, timeout=timeout+10)
    
    report = Path.home() / "reports" / f"report_{handle}_simple.json"
    if not report.exists():
        return {"handle": handle, "site_count": 0, "sites": [], "real_name": ""}
    
    with open(report) as f:
        data = json.load(f)
    report.unlink()  # clean up
    
    claimed = {}
    real_name = ""
    for site, info in data.items():
        if not isinstance(info, dict): continue
        status = info.get("status", {})
        if isinstance(status, dict) and status.get("status") == "Claimed":
            url = status.get("url", "")
            ids = status.get("ids", {})
            fn = ids.get("fullname", "")
            if fn and not real_name:
                real_name = fn
            claimed[site.lower()] = url
    
    return {
        "handle": handle,
        "site_count": len(claimed),
        "sites": list(claimed.keys()),
        "real_name": real_name,
        "profiles": claimed
    }
```

**Rate limit:** 1 second between calls. 56 handles at 12s timeout = ~12 minutes total.

**Best sites found** on Instagram handles: Twitter/X, YouTube (channel + user entries), SoundCloud, Vimeo, GitHub, Pinterest, Telegram.

### Bypassing the 25K Daemon Backlog

The maigret enricher daemon polls `lead_scraper.oliabo_leads WHERE status='pending_maigret'`. When the backlog is large (25K+), priority handles take too long. Solution:

1. Insert handles into DB with `status='pending_maigret'`, `source='instagram'`
2. Run maigret directly (loop above) — don't wait for the daemon
3. Update DB records to `status='enriched'` with social_data JSONB

## Step 4: Tag by Lead Type

Analyze the display name and real name to classify each handle:

| Lead Type | Detection | Score |
|-----------|-----------|-------|
| `UGC_Creator` | Display name contains: ugc, creator, content, influencer, coach, "social voice" | 15 |
| `Business` | Display name contains: market, shop, nutrition, cafe, store, co., inc | 5 |
| `Instagram_Follower` | Everything else — individual accounts | 10 |

**Known edge cases:**
- `bnaqvi` = Bobby Naqvi (6 sites) — display name "Baneen", maigret found "Bobby Naqvi" — name mismatch means it's an Instagram-specific username
- `kallivera` = Kalli Vera (YouTube channel) — UGC creator with YouTube channel and SoundCloud
- `cre8tivestef` = Stef (Millennial Mom UGC Creator) — clear UGC tag from display name

## Step 5: Insert into Leads DB

Target: `leads_db.public.leads` on `100.118.53.47` (user: `gamma_fleet`).

Schema:
```sql
INSERT INTO public.leads 
(first_name, last_name, email, phone, source, lead_type, notes, social_profiles, status, score)
VALUES (...);
```

- `first_name` / `last_name` — parsed from maigret real_name or IG display name
- `source` — `'instagram_sipology_followers'` (or relevant source tag)
- `lead_type` — `'UGC_Creator'`, `'Instagram_Follower'`, or `'Business'`
- `social_profiles` — JSONB with Instagram URL + any cross-platform URLs found by maigret
- `score` — 15 for UGC, 10 for followers, 5 for businesses

## Performance

- 56 handles from 6 screenshots: ~90 minutes total (OCR 5min + maigret 75min + DB insert 10min)
- Maigret timeout of 10-12s with 25 sites is the bottleneck — each handle takes ~15s
- Batch into grupos of 5-10 for intermediate verification
- `execute_code` times out at 300s — split into batches if more than 50 handles