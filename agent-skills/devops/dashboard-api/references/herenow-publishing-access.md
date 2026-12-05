# here.now Publishing Access (SuccessBrian OS fleet)

Verified Aug 24 2026. here.now is the fleet's site/dashboard host. Sites serve at `{slug}.here.now`.

## Account

- **email:** aiprofits.2025@gmail.com
- **plan:** free (personal, no workspace/subdomain)
- **role:** admin

## API key

- **Location:** `~/.herenow/credentials` (chmod 600, single line = raw key). NOT in env vars.
- **Never** pass it via `--api-key` in interactive shells; the credentials file is the canonical storage.
- Verify the key is live with: `curl -sS https://here.now/api/v1/accounts -H "Authorization: Bearer $(cat ~/.herenow/credentials)"`

## SHARED-CREDENTIALS RULE (the key insight)

Every Hermes profile runs as the same Linux user `successbrian`, so `~/.herenow/credentials`
is the SAME file for every agent. Any agent (dealsdesk, oliabo-*, etc.) can publish to this
one account WITHOUT its own key or a separate install — just call publish.sh by absolute path.

Correct path:
`/home/successbrian/.hermes/profiles/altair/skills/here-now/scripts/publish.sh`

(The older `~/.agents/skills/here-now/` path seen in earlier docs is STALE.)

## Publish / update

```bash
PUB=/home/successbrian/.hermes/profiles/altair/skills/here-now/scripts/publish.sh
bash $PUB /path/to/site-dir                         # new site (index.html at dir root)
bash $PUB /path/to/site-dir --slug my-slug          # update existing
bash $PUB /path/to/site-dir --client dealsdesk      # tag attribution
```

- With the key present (auto-read from `~/.herenow/credentials`), publishes are PERMANENT.
- Without a key, publishes are anonymous and expire in 24h.
- `--client` takes the platform/harness name (e.g. `dealsdesk`), not the bot persona.

## Free-plan caveats (do NOT promise these to agents)

- Version history is recorded but locked — unlocks only on paid upgrade. No rollback on free.
- No custom domains.
- No team workspace (workspaces require paid). All publishes land under aiprofits.2025@gmail.com.

## Existing sites (dashboard-api project, same account)

- https://zephyr-epoch-5k5v.here.now/
- https://flint-vision-xcnf.here.now/
- https://granite-cedar-8zed.here.now/

## Docs

- Vendor docs: https://here.now/docs
- Generic how-to: bundled `here-now` skill (hub-installed — do NOT edit; this file is the ecosystem-specific layer).
