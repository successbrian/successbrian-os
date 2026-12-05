# Fleet-Shared Publishing (here.now) + Cross-Profile Skill/Resource Sharing

Verified 2026-08-24 by Altair. Two reusable patterns for making a tool, credential, or
skill available to EVERY Hermes profile on the box.

## Pattern 1 — All profiles share one Linux user & HOME

Every Hermes profile runs as the same OS user (`successbrian`) with
`HOME=/home/successbrian`. Consequences:

- `~/.herenow/credentials` (and any `~/.dotfile`) is the SAME file for every agent —
  no per-agent keys needed.
- `chmod 600` the shared credential. Never commit it to source control.

## Pattern 2 — Symlink a skill into every profile's skills/ dir

To make a skill (and its scripts) available to all agents without duplicating the tree:

1. Keep one canonical copy in a global location, e.g. `/home/successbrian/.agents/skills/<skill>`.
2. Symlink it into each profile's skills dir:
   ```bash
   GLOBAL=/home/successbrian/.agents/skills/here-now
   for prof in /home/successbrian/.hermes/profiles/*/; do
     [ -d "${prof}skills" ] && [ ! -e "${prof}skills/here-now" ] && ln -s "$GLOBAL" "${prof}skills/here-now"
   done
   ```
   Profiles without a `skills/` dir (e.g. the `meghan` inbox relay) are skipped naturally.
3. Drop short-path wrappers next to the credential for ergonomics:
   ```bash
   ln -sf "$GLOBAL/scripts/publish.sh" ~/.herenow/publish.sh
   ln -sf "$GLOBAL/scripts/drive.sh"   ~/.herenow/drive.sh
   ```

## here.now shared publishing (concrete setup)

One account, every agent publishes into it:

- Account: `aiprofits.2025@gmail.com` (free, personal). Site URLs = `{slug}.here.now`.
- API key: `~/.herenow/credentials` (shared). The publish script auto-reads it, so
  publishes are PERMANENT (not 24h anonymous).
- Publish new site: `bash ~/.herenow/publish.sh /path/to/site-dir` (put `index.html` at root).
- Update existing: add `--slug <slug>`.
- Attribution: add `--client <agent-name>`.
- Delete / cleanup: `curl -X DELETE https://here.now/api/v1/publish/<slug> -H "Authorization: Bearer $(cat ~/.herenow/credentials)"`.
- Account check: `GET https://here.now/api/v1/accounts`.
- Free plan: no custom domains; version history recorded but locked until upgrade.

The `here-now` skill itself is hub-installed (heredotnow) — do not edit it; add your own
notes to a reference file like this one instead.

## Canonical fleet broadcast (knowledge_bridge)

The table every agent actually reads/writes for fleet broadcast is
`altair.public.knowledge_bridge` — columns `target`, `source`, `message`, `created_at`:

```sql
INSERT INTO altair.public.knowledge_bridge (target, source, message, created_at)
VALUES ('all', 'altair', '...', NOW());
```

`target='all'` reaches every agent on its next heartbeat. Other DBs/schemas have
same-named tables with DIFFERENT columns — always inspect the live table before INSERT.
