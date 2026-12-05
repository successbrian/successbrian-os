# msv-worker SyntaxError Crash-Loop — Sep 15 2026

## Incident Summary
All 3 `msv-worker@1/2/3` services entered crash-loops simultaneously, each restarting via systemd `Restart=always`. Restart counters hit 24 (worker@2), 23 (worker@3), 5 (worker@1).

## Root Cause
`/home/people_enricher/workers/msv_worker.py` line 23 — the `sql()` function's `subprocess.run` call had an unterminated string literal:

**Broken:**
```python
["psql -h 127.0.0.1 -p 6432 -U successbrian -d ecosystem_central
 "-t", "-A", "-c", query],
```

**Fixed:**
```python
["psql", "-h", "127.0.0.1", "-p", "6432", "-U", "successbrian", "-d", "ecosystem_central",
 "-t", "-A", "-c", query],
```

The single concatenated string was likely introduced during the PgBouncer port-change session (Sep 12) when DB host/port parameters were being updated across scripts.

## Error Evidence
- **Journal**: `SyntaxError: unterminated string literal (detected at line 23)` in `msv_N.err` log files
- **systemd**: `Main process exited, code=exited, status=1/FAILURE`
- **Python check**: `python3 -c "import py_compile; py_compile.compile('/home/people_enricher/workers/msv_worker.py', doraise=True)"` → SyntaxError

## Diagnostic Procedure (for future crash-loops)
When ALL workers of a type crash simultaneously:
1. **Check script syntax first**: `python3 -c "import py_compile; py_compile.compile('<script>', doraise=True)"`
2. Check journal: `sudo journalctl -u "<service>" --no-pager -n 30 | tail -10`
3. Check `.err` logs: `sudo tail -5 /var/log/people_enricher/<name>.err`
4. If SyntaxError found → fix script, then `systemctl reset-failed` + `start`
5. Do NOT investigate service configs — shared script is the common denominator

## Fix Procedure
1. Fix the Python syntax error in the script
2. Verify: `python3 -c "import py_compile; py_compile.compile('<script>', doraise=True); print('OK')"`
3. `sudo systemctl reset-failed <service>@1 <service>@2 <service>@3`
4. `sudo systemctl start <service>@1 <service>@2 <service>@3`
5. Verify: `sudo systemctl is-active <service>@1` and `pgrep -af "<worker_script>"`
6. Run enrichment service monitor to confirm all-green

## Post-Fix Verification (Sep 15 2026)
- All 3 workers active/running (PIDs 63024/63025/63026)
- Worker log: "MSV worker 1 starting — processing MSV lookups" (clean start, no errors)
- Enrichment service monitor: 4s run, 0 restarts needed
- Monitor timer: enabled, active, 5-min cycle confirmed
