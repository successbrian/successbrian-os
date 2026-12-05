# AnythingLLM API Key — Triple-Location Trap (Aug 27 2026)

## Symptom

Agent X runs every cycle, logs "Output written to intel_buffer" (PG write works), but
`Memory written to AnythingLLM` never appears. Or worse: cycles run, agent thinks
everything is fine, but the agent is silently 401'ing on every AnythingLLM call.

Direct curl of the API with the agent's key returns:

```json
{"error":"No valid api key found."}
```

…with **HTTP 200**. That JSON-in-200 is the unmistakable signature of a stale key on a
healthy AnythingLLM service. Never blame the service, embedding, or OLLAMA_BASE_PATH
when you see this exact error — the service is up and the request reached it.

## The three places an ANYTHING_KEY can live

Agents in this ecosystem read their API key from one of three locations, and they can
disagree silently. Always cross-reference all three before declaring a key "valid":

1. **SQLite `api_keys` table** in the `anythingllm` database — single source of truth.
   List live keys:
   ```bash
   PGPASSWORD="Mem0ry_Wr1t3!2026" psql -h 127.0.0.1 -U memory_writer -d anythingllm \
     -t -A -c "SELECT id, name, secret FROM api_keys;"
   ```
   Live keys today (Aug 27 2026):
   - id 1: `brx-f0e823115544-437ca8b9d060` (`successbrian-agents`) — STALE Postgres
     shadow, returns the same "No valid api key" error
   - id 4: `MR0NA43-5B5M2GD-HEQFHCP-D2J4CFZ` (`meghan-alpha-ceo`) — **THE LIVE KEY**
   - ids 2, 3 (`nova-test-key`, `nova-vibe-key`) — test/dev keys

2. **Live systemd unit** `/etc/systemd/system/<service>.service` — what actually runs.
   ```bash
   grep ANYTHING_KEY /etc/systemd/system/meghan-alpha-kilocode.service
   ```
   If you see a key here that is NOT in the SQLite `api_keys` table, the systemd
   unit is wrong (e.g. the `brx-c2d3ce88...` key that lived in many files but was
   rotated out without updating all service files).

3. **Stale home-dir copies** `/home/successbrian/<service>.service` — TEMPLATES, not
   used by systemd. Editing them does nothing. This is a recurring trap because
   `find / -name "*meghan*.service"` returns both, and the home-dir one is easier
   to read.

## Real-world example: Meghan 401'ing for ~4 months (Aug 27 fix)

`meghan-alpha-kilocode.service` had:
```
Environment=ANYTHING_KEY=brx-c2d3ce88f2dac706a6917388ca067dc5-4cba9ea17d3efe87084fa53b
```

But the live SQLite `api_keys` table only had `MR0NA43-5B5M2GD-HEQFHCP-D2J4CFZ`.
Meghan's `query_anythingllm` had a try/except that returned `""` on failure, and
`write_memory_to_anythingllm` had a try/except that logged `WARNING` and returned
`False` — both swallowed the 401 silently. Meghan was "running" the whole time,
writing to `intel_buffer` fine, but NEVER actually writing memory snapshots to
AnythingLLM.

**The fix (applied Aug 27 23:50):**
```bash
# 1. Fix the systemd unit
sudo sed -i 's|brx-c2d3ce88f2dac706a6917388ca067dc5-4cba9ea17d3efe87084fa53b|MR0NA43-5B5M2GD-HEQFHCP-D2J4CFZ|' \
  /etc/systemd/system/meghan-alpha-kilocode.service

# 2. Fix the script's default fallback (so re-deployments don't regress)
sudo sed -i 's|brx-c2d3ce88f2dac706a6917388ca067dc5-4cba9ea17d3efe87084fa53b|MR0NA43-5B5M2GD-HEQFHCP-D2J4CFZ|g' \
  /root/meghan_alpha_kilocode.py

# 3. Bump the query timeout — 5s is too tight for cold Ollama inference
sudo sed -i 's|urlopen(req, timeout=5)|urlopen(req, timeout=60)|' \
  /root/meghan_alpha_kilocode.py

# 4. Apply
sudo systemctl daemon-reload
sudo systemctl restart meghan-alpha-kilocode.service

# 5. Verify (watch for the new log line in 1-2 cycles)
sudo journalctl -u meghan-alpha-kilocode.service -f | grep "Memory written"
```

After 60s, journal showed `Memory written to AnythingLLM (doc: ?)` — first
successful write in months.

## Quick diagnostic — does a candidate key work?

```bash
KEY="MR0NA43-5B5M2GD-HEQFHCP-D2J4CFZ"
curl -s -o /dev/null -w "%{http_code}\n" \
  -H "Authorization: Bearer $KEY" \
  http://127.0.0.1:3001/api/v1/workspaces
# 200 + JSON workspace list = key works
# 200 + `{"error":"No valid api key found."}` = stale/wrong key
# 000 = service is down
```

If the candidate key is wrong, run the SQLite query above to find the real one
instead of guessing from config files.

## Pitfalls

- **Don't fix the home-dir copy and call it done.** The template at
  `/home/successbrian/<service>.service` is not what systemd uses. Always grep
  `/etc/systemd/system/`.
- **Don't trust the error message "401 Unauthorized".** AnythingLLM returns the
  auth-failure as `{"error":"No valid api key found."}` with HTTP 200, not as a
  401. A bare `curl` HTTP code check passes — read the body.
- **Don't widen the except clause to "see" the error.** If the agent swallows
  exceptions silently, that's the bug. The fix is to add explicit `LOG.warning(f"Auth failed: {e}")`
  so the next person doesn't have to spend an hour finding the silent failure.
- **Don't bump timeouts before checking auth.** A 5s timeout on a cold model can
  mask an auth error too — but the auth error is the bigger problem. Check the
  SQLite `api_keys` table first.
- **Don't apply the same fix to legacy script AND kilocode script** without also
  updating the systemd unit. All three are needed when the key rotates.
