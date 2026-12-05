# Aug 28, 2026 — Pipeline Saturation Session Notes

## oliabo_nashville Pipeline State
| Metric | Value |
|--------|-------|
| Total pipeline | 843,772 |
| CA entries | 843,752 (99.98%) |
| MN/TN/MO | 17 |
| **Contamination** | **100% CA** — not Nashville TN |

This scout was used to prospect for Dream Big Fresno (Aug 15, 2026). The `oliabo_nashville` pipeline is functionally identical to `oliabo-fresno` — both are CA-only. No cross-city discovery value.

## Discovery Yield This Session

| Source | Found | Net New |
|--------|-------|---------|
| NPI edge taxonomies (10 × 6 cities) | 225 candidates | **3** |
| Blue Moon Yoga (59 names) | 59 names | **0** (all existed) |
| Four Corners Yoga (8 names) | 8 names | **0** (all existed) |
| Zen Den Studio (5 names) | 5 names | **0** (all existed) |
| SearXNG | 0 URLs | **0** |
| web_search | Wikipedia/tourism | **0** |

## Root Cause: Database Saturation
The Fresno metro pipeline has been worked by `oliabo-fresno`, `oliabo-atlanta`, and `oliabo-chicago` scouts Jul-Aug 2026. Every yoga instructor, NPI healthcare provider, and wellness business staff member is already in the DB.

**Dedup evidence:** `nashville_search` source alone has 115,268 Fresno metro entries. Aleyna Besmer (a Four Corners Yoga instructor) has 80+ duplicate rows in `people.people` under various sources — the same person discovered and re-discovered by multiple scouts.

## Working cURL Sites (Aug 28 Verification)

| Site | Status | h2 Count | Notes |
|------|--------|----------|-------|
| `bluemoonyogastudios.com/meet-the-team/` | ✅ 245KB | 60 | `<h2>` tags with names (data-bg = 0) |
| `fourcornersyoga.com/team/` | ✅ 117KB | 8 | Plain h2 names |
| `zendenstudio.wixsite.com/home/team` | ✅ 522KB | 5 | Plain h2 names |
| `toweryogafresno.com/dt_team/` | ❌ 178B | — | Broken/empty, skip |
| `toweryogafresno.com/our-team/` | ✅ 179B | — | Just redirects |
| `anewdawn.massagetherapy.com/about-the-practitioner` | ✅ 24KB | 0 | Practitioner name in page text |
| `intently.co/suppliers/...` | ✅ 41KB | 0 | Email extraction only |
| `kfsn.com/team/` | ✅ 445KB | 0 | Nav noise, not person names |

## A2A Reporting Pattern (Verified Working)

```python
# A2A hub — curl subprocess, URL in file body
payload = json.dumps({
    "jsonrpc": "2.0", "method": "message/send",
    "params": {"from": "oliabo-nashville", "to": "altair",
               "message": json.dumps(report)},
    "id": int(time.time())
})
subprocess.run(['curl', '-sL', '--max-time', '10', '-X', 'POST',
    '-H', 'Content-Type: application/json', '-d', payload,
    'http://100.118.196.66:18087/'],
    capture_output=True, text=True, timeout=15)
# Response: {"sent": true, "delivery": "queue"}

# agent_reports — JSON escaping fix
details_json = json.dumps(report)
details_escaped = details_json.replace("'", "''")
summary_escaped = summary.replace("'", "''")
sql = f"INSERT INTO lead_scraper.agent_reports (agent_name, report_type, summary, details) VALUES ('oliabo-nashville', 'fresno_scout_cycle', '{summary_escaped}', '{details_escaped}'::jsonb);"
subprocess.run(['psql', '-h', '127.0.0.1', '-U', 'memory_writer', '-d', 'ecosystem_central', '-c', sql], ...)
# NOTE: %s placeholders do NOT work in psql -c — use f-string with manual escaping
```
