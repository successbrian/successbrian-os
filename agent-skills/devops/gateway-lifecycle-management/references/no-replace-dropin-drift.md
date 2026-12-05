# no-replace.conf Drop-In Drift — Sep 4 2026

## Incident
`hermes-gateway.service` entered auto-restart loop (activating → deactivating every ~6s) despite having a drop-in file named `no-replace.conf` intended to remove the `--replace` flag.

## Root Cause
The drop-in file **still contained `--replace`**:

```ini
# /etc/systemd/system/hermes-gateway.service.d/no-replace.conf
[Service]
ExecStart=
ExecStart=/home/successbrian/.hermes/hermes-agent/venv/bin/python -m hermes_cli.main gateway run --replace
```

The same pattern was correctly applied to `oliabo-edina` (Task #135):
```ini
# /etc/systemd/system/hermes-gateway-oliabo-edina.service.d/no-replace.conf
[Service]
ExecStart=
ExecStart=/home/successbrian/.hermes/hermes-agent/venv/bin/python -m hermes_cli.main gateway run
```

## Systemic Pattern
**Fix propagation failure**: When a `--replace` fix is applied to ONE gateway profile via drop-in, it must be audited/applied to ALL gateway profiles. The filename `no-replace.conf` is misleading if it still contains `--replace`.

## Detection
```bash
# Check ALL gateway drop-ins for --replace
grep -r --replace /etc/systemd/system/hermes-gateway*.service.d/
# Every file should have NO --replace in the ExecStart line
```

## Fix Applied (Sep 4 2026)
Updated hermes-gateway no-replace.conf to remove `--replace`:
```bash
cat << 'EOF' | sudo tee /etc/systemd/system/hermes-gateway.service.d/no-replace.conf
[Service]
ExecStart=
ExecStart=/home/successbrian/.hermes/hermes-agent/venv/bin/python -m hermes_cli.main gateway run
EOF
sudo systemctl daemon-reload
sudo systemctl restart hermes-gateway.service
```

## Prevention
- Add cross-gateway audit step to gateway lifecycle procedures
- Verify drop-in content matches filename intent
- Include in ecosystem triage radar