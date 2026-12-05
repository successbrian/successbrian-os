# Vault Email Monitoring — Every 30 Min (June 10, 2026)

## Purpose

Monitor `successbrian.vault@gmail.com` for directives from Brian Lathe (`brian.lathe@outlook.com`) and Meghan (`nodeameghan@agentmail.to`). When a directive arrives, extract the full body and store it for action.

## Cron

Job: `oliabo-vault-check` — runs every 30 min (`*/30 * * * *`), no_agent mode.
Script: `~/.hermes/scripts/vault-check.py`

## What It Does

1. Connects to vault Gmail via IMAP SSL
2. Searches last 48 hours of email
3. Checks sender against watch list: `brian.lathe@outlook.com`, `nodeameghan@agentmail.to`
4. Also flags emails with `all agents` or agent name in `To:` field
5. Extracts full body content (plain text)
6. Stores directive in two places:
   - `lead_scraper.agent_reports` table (shared across all agents) with `report_type='directive'`
   - `/tmp/vault_directive.txt` (quick access file)

## Credentials

- Email: successbrian.vault@gmail.com
- App Password: rzwm hyed smgq oyrg
- Server: imap.gmail.com:993

These credentials are shared with all agents via the vault email. Do not document them in agent-specific files.

## NOT Shared

This vault email is shared across all agents. Only `oliabo.edina@gmail.com` is agent-specific for the Oliabo Edina prospector. Other agents must obtain their own email and credentials.
