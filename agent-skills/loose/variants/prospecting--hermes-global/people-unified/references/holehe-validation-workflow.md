# Holehe Email Validation — Send Workflow

## The Rule
Before sending any email, verify it with holehe. If holehe finds the email registered on any major service, it's valid. If holehe returns nothing, mark it invalid and skip.

## Daily Schedule

### Pre-validation (starts 3:00 AM daily)
The `holehe-validator.py` script runs continuously, validating Edina-area prospect emails.
Picks the highest-scored unvalidated email, checks it via holehe (121 services), marks valid or invalid.
~12 seconds per email via CLI. Continuous loop with 2s polite delay between checks.
Runs until all Edina-area emails are validated, then sleeps 1 hour and rechecks for new ones.

### Send Window
| Day | Send Time | Validation Window |
|-----|-----------|-------------------|
| Mon-Fri | **6:00 AM** | 3h (3am→6am) ≈ 900 validated |
| Sat-Sun | **9:00 AM** | 6h (3am→9am) ≈ 1800 validated |

Two cron jobs handle the send timing:
- `edina-send-weekday`: `0 6 * * 1-5` — Mon-Fri at 6am
- `edina-send-weekend`: `0 9 * * 0,6` — Sat-Sun at 9am

The holehe validator cron: `0 3 * * *` — starts at 3am daily.

### Send Query
Send script only picks `holehe_status = 'valid'` emails:
```sql
SELECT p.* FROM people.people p
JOIN people.emails e ON e.person_id = p.id
WHERE 'geo:edina_25mi' = ANY(p.tags)
  AND p.lead_score >= 40
  AND e.holehe_status = 'valid'
  AND NOT EXISTS (SELECT 1 FROM people.email_tracking et WHERE et.person_id = p.id AND et.event_type = 'sent')
ORDER BY p.lead_score DESC LIMIT 250;
```

### Fallback Chain
If holehe can't validate an email — skip entirely. Next highest-scored prospect moves up. Never send to an unvalidated email.

## Holehe Status Values
| Status | Meaning | Action |
|--------|---------|--------|
| NULL | Not yet checked | Will be validated on next cycle |
| 'valid' | Found on 1+ services | Can send |
| 'invalid' | Not found on any service | Skip permanently |

## Performance
~12 seconds per email via CLI. The continuous validator runs as a detached screen session (not via cron's no_agent mode, which has a timeout). Pattern:
```bash
cd /home/successbrian && screen -dmS holehe-validator bash -c \
  "python3 /home/successbrian/.hermes/profiles/oliabo-edina/scripts/holehe-validator.py"
```

## Pitfall: CLI vs Library
Don't try to import holehe as a Python module — it's a CLI tool. Use subprocess.run() with the binary path:
```python
holehe_bin = "/home/successbrian/.hermes/profiles/oliabo-edina/home/.local/bin/holehe"
r = subprocess.run([holehe_bin, email], capture_output=True, text=True, timeout=30)
```

The absolute path is required. The `~` expansion doesn't work correctly in cron contexts.
