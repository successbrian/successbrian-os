# Tracker Operations — Start, Restart, Test

## Architecture

```
email-tracker.py (localhost:8089) → Tailscale Funnel → https://k11-alpha.tail957751.ts.net:8443
                                   ↘ Gmail image proxy (filters through Google cache)
```

The tracker is a lightweight Python HTTP server that:
- Serves a 1x1 transparent GIF for open tracking
- 302-redirects for click tracking
- Logs all events to `ecosystem_central.lead_scraper.email_events`
- Updates `open_count`/`quality_boost` on the `emails` table

## Start the Tracker

```bash
cd /home/successbrian/.hermes/profiles/oliabo-edina/scripts
python3 email-tracker.py &
```

This starts on port 8089 in the foreground. Use `background=true` in terminal() or add `&` via shell.

Verify it's running:
```bash
curl -s http://localhost:8089/
# Expected: {"status":"tracker running","port":8089}
```

## Expose via Tailscale Funnel (Public HTTPS)

```bash
# Initial setup (one time):
sudo tailscale funnel --bg 8089

# On reboot, re-run:
sudo tailscale serve --bg --https=8443 8089

# Verify:
curl -s https://k11-alpha.tail957751.ts.net:8443/
# Expected: {"status":"tracker running","port":8089}
```

Tailscale Funnel gives a public HTTPS URL at `k11-alpha.tail957751.ts.net:8443`. Gmail's image proxy can reach this URL to fetch tracking pixels.

## Reboot Survival

**Current state (June 10, 2026):** The tracker runs as a background PID. Reboots kill it.

### Manual recovery after reboot:
```bash
cd /home/successbrian/.hermes/profiles/oliabo-edina/scripts
python3 email-tracker.py &
sudo tailscale serve --bg --https=8443 8089
```

### Future: systemd service (recommended)
```ini
[Unit]
Description=Oliabo Edina Email Tracker
After=network.target postgresql.service

[Service]
Type=simple
User=successbrian
WorkingDirectory=/home/successbrian/.hermes/profiles/oliabo-edina/scripts
ExecStart=/usr/bin/python3 email-tracker.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Save as `/etc/systemd/system/oliabo-tracker.service` and enable with:
```bash
sudo systemctl enable oliabo-tracker
sudo systemctl start oliabo-tracker
```

## End-to-End Test

```bash
# 1. Create a test person + email in the DB
psql -d ecosystem_central -c "
INSERT INTO lead_scraper.people (full_name, city) VALUES ('Test Person', 'Edina') RETURNING id;
"
# Grab the returned UUID

# 2. Create an email for that person
psql -d ecosystem_central -c "
INSERT INTO lead_scraper.emails (person_id, email) VALUES ('<person-uuid>', 'test@example.com') RETURNING id;
"
# Grab the email UUID

# 3. Hit the tracking pixel
curl -s -o /dev/null -w '%{http_code}' \
  "https://k11-alpha.tail957751.ts.net:8443/track/open/<email-uuid>"
# Expected: 200 (serves a 1x1 GIF)

# 4. Verify the event was logged
psql -d ecosystem_central -c "
SELECT event_type, created_at FROM lead_scraper.email_events
WHERE email_id = '<email-uuid>' ORDER BY created_at DESC LIMIT 5;
"
# Expected: opened event with timestamp

# 5. Test click tracking
curl -s -o /dev/null -w '%{http_code}' \
  "https://k11-alpha.tail957751.ts.net:8443/track/click/<email-uuid>?to=https://example.com"
# Expected: 302 redirect

# 6. Verify click event
psql -d ecosystem_central -c "
SELECT event_type, event_data FROM lead_scraper.email_events
WHERE email_id = '<email-uuid>' AND event_type = 'clicked'
ORDER BY created_at DESC LIMIT 3;
"
# Expected: clicked event with event_data showing the destination URL

# 7. Check quality_boost was incremented
psql -d ecosystem_central -c "
SELECT open_count, quality_boost FROM lead_scraper.emails WHERE id = '<email-uuid>';
"
# Expected: open_count=1, quality_boost=5
```

## Tracking Pixel Format

For HTML emails, embed:

```html
<img src="https://k11-alpha.tail957751.ts.net:8443/track/open/{email_uuid}" width="1" height="1" alt="" />
```

For click-tracked links:

```html
<a href="https://k11-alpha.tail957751.ts.net:8443/track/click/{email_uuid}?to=https://peopleorganic.com/event-signup">
  Reserve Your Spot
</a>
```

## Cron Jobs That Interact With the Tracker

| Job | Schedule | Interaction |
|-----|----------|-------------|
| `oliabo-inbox-check` | Every 30 min | Scans for replies, logs 'replied' events in email_events, adds +10 quality_boost |
| `oliabo-social-vetter` | Every 30 min | Runs holehe on 20 emails per cycle, stores social profiles on people table |
| `oliabo-deep-dive` | Every 30 min | Checks Instagram/Twitter for holehe-verified accounts, stores metadata |
| `oliabo-vault-check` | Every 30 min | Reads successbrian.vault@gmail.com for agent directives |

## Troubleshooting

**Tracker not responding on 8089:**
```bash
curl -s http://localhost:8089/ || echo "DOWN - restart it"
```

**Funnel not accessible:**
```bash
tailscale status | grep funnel
# Should show the funnel entry
```

**Gmail not fetching pixels (no open events logged):**
- Check that the tracker URL is NOT localhost (must be the public Funnel URL)
- Gmail caches images for ~24h — opens may be delayed
- Use a fresh email (not one you already opened in Gmail) to test

**Process management:**
```bash
# Find the tracker PID
ps aux | grep email-tracker.py | grep -v grep

# Kill and restart
kill <PID>
cd /home/successbrian/.hermes/profiles/oliabo-edina/scripts && python3 email-tracker.py &
```
