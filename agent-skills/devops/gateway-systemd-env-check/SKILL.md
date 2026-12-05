---
name: gateway-systemd-env-check
description: Check systemd services have provider API keys.
tags: [gateway, systemd, deepseek, env, provider]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Gateway Systemd Env Check

## Core Rule

**A gateway can be `systemctl is-active` = `active (running)` while being completely non-functional** if its default model provider's API key is not in the systemd service's Environment block.

**Proof (Sep 11, 2026):** Both `oliabo-drjerry-zoom` and `oliabo-followup` were `active (running)` for hours, defaulting to `deepseek-v4-pro`, but DeepSeek API key was NOT in their systemd Environment blocks. `systemctl start` fixed both immediately.

## Detection

```bash
# 1. Check gateway status
systemctl is-active hermes-gateway-<profile>    # May say "active"

# 2. Check if the API key is in the service env
sudo systemctl show hermes-gateway-<profile> -p Environment | tr ' ' '\n' | grep -E "API_KEY|TOKEN|SK-"

# 3. Verify provider is reachable
hermes --profile <profile> fallback
# Should show "Primary: ... + N fallback entries", NOT "No fallback providers configured"
```

## Fix — inject the provider key

```ini
# /etc/systemd/system/hermes-gateway-<profile>.service
[Service]
Environment="SONIC_BASE_URL=http://127.0.0.1:11439/v1"
Environment="OPENROUTER_API_KEY=..."
```

Then:
```bash
sudo systemctl daemon-reload
sudo systemctl restart hermes-gateway-<profile>
```

## Rule

If a profile's `config.yaml` has `default: deepseek-v4-pro` or any provider requiring an API key, that key MUST be in the systemd Environment block. Cron-level fallbacks don't help because the gateway boot fails before reaching the fallback chain.

## Checklist (before declaring a gateway "fixed")

- [ ] `systemctl is-active` returns "active"
- [ ] `systemctl show ... Environment` contains required API key(s)
- [ ] `hermes --profile <profile> fallback` shows working chain
- [ ] A2A hub registration is current (not stale)
- [ ] At least one task processed successfully
