# Systemd ExecStart — Shell Operator Pitfall (Aug 28 2026)

**Complement to:** `references/systemd-oneshot-exit-code-pitfall.md`

## Pitfall: `|| true` in ExecStart is silently ignored

systemd `ExecStart=` does NOT invoke a shell by default. Any attempt to use
shell operators (`||`, `&&`, `;`) directly in `ExecStart=` is silently ignored:

- `||` is parsed as a literal argument to the binary, not as a logical OR
- `&&`, `;`, `>`, `2>&1` — same problem
- The service will still fail on non-zero exit codes, confusingly

**ALWAYS** wrap shell-operator commands in `/bin/sh -c`:

```ini
# WRONG — shell operators ignored, service still fails:
ExecStart=/usr/bin/python3 /path/to/script.py || true

# RIGHT — shell interprets || true:
ExecStart=/bin/sh -c '/usr/bin/python3 /path/to/script.py || true'
```

## Real-world fix (Aug 28 2026)

`msv-throughput-check.service` had:
```ini
ExecStart=/usr/bin/python3 /home/unified_people_pipeline/scripts/check_msv_throughput.py || true
```

The `|| true` was silently ignored. Service still exited 1 on the :15 timer
every cycle because the throughput-check script returns exit 1 when "behind".

After fixing to:
```ini
ExecStart=/bin/sh -c '/usr/bin/python3 /home/unified_people_pipeline/scripts/check_msv_throughput.py || true'
```

Followed by `sudo systemctl daemon-reload`, the next timer trigger reported
clean `active (exited)` status.

## Detection

If a `Type=oneshot` service is failing but:
- journal shows the script ran to completion,
- data was correctly written,
- and ExecStart contains `||` or `&&` or `;`,

…the shell operator is being ignored. Wrap in `/bin/sh -c`.
