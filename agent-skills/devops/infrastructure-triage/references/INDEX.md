---
name: infrastructure-triage/references/INDEX
description: Quick index of all reference files in this skill — the SKILL.md is over 100K and can't be patched; this file is the authoritative map.
---

# Infrastructure Triage — Reference Index

The SKILL.md has hit the 100K-character size limit. This INDEX is the authoritative map. **Read the relevant reference, not the whole SKILL.md.**

## Operating principle
SKILL.md has the agent-autonomy mandate (FIX, don't just discover — Brian doesn't understand tech internals). The actual recipes and pitfalls live in `references/`.

## Reference map (by topic)

### systemd & service management
- `systemd-oneshot-exit-code-pitfall.md` — Type=oneshot services that report state via exit code (always return 0; state goes to DB)
- `kill-loop-respawn-anchors.md` — detecting systemd respawn loops
- `service-kill-and-zombie-detection.md` — clean-kill recipes for various services
- `openclaw-fnm-reinstall.md` — gateway-specific recovery
- `openclaw-npm-repair.md` — gateway-specific recovery
- `telegram-conflict-resolution.md` — Telegram 409 conflict patterns
- `2026-08-16-gateway-sprawl-reboot.md` — when too many gateways fight for the same port
- `dealsdesk-common-failures.md` — DealsDesk-specific

### Database & SQL
- `bash-sql-vs-python-sql.md` — **NEW Aug 27 2026** — `$N` shell expansion, column-name traps, cross-table ownership
- `external-sql-schema-verification.md` — verify LLM-provided SQL against live schema
- `postgresql-partial-index-on-conflict.md` — when ON CONFLICT misses the index
- `k11-local-db-connection.md` — local socket vs network connection patterns
- `postgres-upsert-debugging.md` — UPSERT-specific pitfalls
- `db-schema-inventory-aug10.md` — what lives where
- `gamma-health-db-queries.md` — production health-check queries
- `preflight-schema-people-unified-aug18.md` — schema check before destructive ops
- `people-people-bloat-diagnosis.md` — bloat diagnosis on people.people
- `ecosystem_table_locations.py` — where each table lives

### Resource & process management
- `ollama-llama-server-zombie.md` — **dual-process MAX_LOADED_MODELS=2 + systemctl-stop-survives-SIGTERM pattern (the ollama fix)**
- `ollama-cpu-inference-performance.md` — when ollama IS allowed to run
- `scraper-zombie-detection.md` — Playwright scraper-specific
- `2026-08-04-mavity-systemd-integration.md` — mavity-specific

### Decision & governance
- `durable-fixes-aug27-2026.md` — **Aug 27 2026 durable fixes** (DB idle timeouts + ollama caps + brian-locked local-inference policy + autonomous triage pattern)

### Network & infrastructure
- `node-topology.md`, `node-topology-aug2026.md` — current fleet topology
- `tailscale-ssh.md` — remote access
- `proxy-health-check-body-validation.md` — proxy health checks
- `host-hard-lock-forensics.md` — hard-locked host debugging
- `hermes-searxng-config-pitfalls.md` — SearXNG-specific
- `hermes-terminal-process-launch.md` — terminal tool quirks
- `stale-code-detection.md` — when a deployed script is out of date

### Sessions & retrospectives
- `2026-08-05-dealsdesk-recovery.md`, `2026-08-06-deepseek-402-cascade.md`, `2026-08-03-telegram-conflict-resolution.md`, `2026-07-29-triage-session.md` — chronological session logs

### Patterns
- `master-health-check-pattern.md` — the canonical health-check template
- `listen-notify-push-pattern.md` — Postgres LISTEN/NOTIFY for real-time push
- `openrouter-free-model-fallback.md` — LLM provider fallbacks
- `anythingllm-ingestion-fix.md` — knowledge-base ingestion
- `n8n-workflow-management.md` (in devops/n8n) — workflow management
- `2026-08-08-saturday-deepdive.md`, `2026-08-09-enhanced-saturday-deepdive.md` — weekly recap

### 2026-08-27 fresh (this session)
- `durable-fixes-aug27-2026.md` — covers DB timeouts + ollama caps + autonomous triage
- `bash-sql-vs-python-sql.md` — bash `$N` eating variables in SQL (class-level)

## Scripts (in `scripts/`)
- `telegram_monitor.sh` — Telegram gateway health
- `telegram_restart.sh` — gateway recovery
- `auto-triage.sh` — autonomous triage (cross-references decision_registry + knowledge_bridge + live state)
- `radar-agent-pattern.sh` — multi-source query demo

## When in doubt
1. Check this INDEX for the right reference
2. If the topic isn't covered, add a new reference file following the same pattern
3. Update this INDEX after adding

The SKILL.md's main role is now the agent-autonomy mandate and the cross-reference table at the top. Everything operational lives in references/.
