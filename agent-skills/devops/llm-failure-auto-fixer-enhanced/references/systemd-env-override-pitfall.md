# Systemd Environment Override Pitfall

**Date:** 2026-09-05
**Severity:** Config drift between profile YAML and running service
**Status:** Documented with detection pattern

## Symptom

Profile `config.yaml` shows correct fallback chain (`kilo-auto/free`), but agent continues hitting errors from an old model (`minimax-m3:free` 429s). Config file edits alone do not fix the issue.

## Root cause

The agent runs as a systemd service with hardcoded `Environment=KILOCODE_MODEL=...` in the unit file. Example:

```ini
# /etc/systemd/system/meghan-alpha-kilocode.service
Environment=KILOCODE_MODEL=minimax/minimax-m3:free
```

This overrides whatever is in the profile's `config.yaml`. The service inherits the unit file env, not the YAML.

## Detection commands

```bash
# 1. Check service unit env
systemctl show meghan-alpha-kilocode.service -p Environment | grep MODEL

# 2. Inspect running process env
cat /proc/<pid>/environ | tr '\0' '\n' | grep KILOCODE_MODEL

# 3. Compare with profile config
python3 -c "import yaml; print(yaml.safe_load(open('/home/successbrian/.hermes/profiles/altair/config.yaml'))['fallback_providers'])"
```

## Fix procedure

```bash
# 1. Patch unit file
sudo sed -i 's/KILOCODE_MODEL=<old-model>/KILOCODE_MODEL=<new-model>/' /etc/systemd/system/<service>.service

# 2. Reload systemd
sudo systemctl daemon-reload

# 3. Restart service
sudo systemctl restart <service>.service

# 4. Verify
systemctl show <service> -p Environment | grep MODEL
journalctl -u <service>.service --since "1min ago" | grep -i model
```

## Fleet-wide audit pattern

Search all service units for hardcoded model overrides:

```bash
grep -r "KILOCODE_MODEL\|LLAMA_MODEL\|OPENAI_MODEL" /etc/systemd/system/*.service
```

Any service with a hardcoded model is a config-drift risk independent of profile YAML changes.

## Generalization

This pattern applies to any environment variable that:
1. Exists in both profile `config.yaml` and systemd `Environment=`
2. Controls runtime behavior (model selection, API endpoints, credentials)
3. Can drift when config is updated but service unit is not

Audit these pairs after every config change:
- `KILOCODE_MODEL` ↔ profile `fallback_providers`
- `LLAMA_MODEL` ↔ profile Ollama config
- `ANYTHING_KEY` ↔ profile API keys
- `PG_*` ↔ database connection configs
