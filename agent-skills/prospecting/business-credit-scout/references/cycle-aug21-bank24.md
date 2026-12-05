# Cycle Aug 21 cron #5 — Bank #24 (ERP / CRM / e-commerce / self-host email / CMS)

## Theme
Second post-OCA pivot. Bank #22/#23 exhausted OCA + self-host/SMB platforms + practice-mgmt.
Bank #24 targets the next tier of business-owner-facing repos: ERP (erpnext), CRM (espocrm),
e-commerce (magento2), publishing (ghost), self-host email (mailcow/mailu/roundcube), SMB
git-hosting (gitea/gogs), team-comm (rocket.chat/mattermost), self-host cloud (seafile),
dev-platform (sourcegraph), CMS (joomla/drupal). All 15 verified NOT in the 325-repo mined set.

## Repos mined (15, full-history `--filter=blob:none --no-checkout`)
erpnext/erpnext, espoCRM/espocrm, magento/magento2, ghost/Ghost, mailcow/mailcow-dockerized,
mailu/mailu, roundcube/roundcubemail, gitea/gitea, gogs/gogs, rocket.chat/Rocket.Chat,
mattermost/mattermost, seafile/seafile, sourcegraph/sourcegraph, joomla/joomla-cms, drupal/drupal.

## Result
832 founder-grade candidates (grade>=2) → inserted 17 grade-3 personal-domain leads,
ids 245888920–245888936 (17 status='new'). 3 skipped (already existed).

## Pitfalls discovered this cycle
- **`nextcloud/nextcloud` is a DEAD repo** (git returns "could not read Username" = 404/auth
  prompt). The real server repo is `nextcloud/server` (already mined bank #10). Do NOT add
  `nextcloud/nextcloud` to any bank — it fails CLONE_FAIL.
- **`UnicodeDecodeError` on `git log` (0xf6 byte = Latin-1 'ö'):** `subprocess.run(..., text=True)`
  defaults to strict UTF-8 decode and crashes mid-run on non-UTF-8 author names (German/Scandi
  accented names in drupal/joomla/magento). Fix: pass `encoding='utf-8', errors='replace'` to
  BOTH the clone and the `git log` subprocess calls. Without it the whole pipeline dies after
  partial clone work (first bank #24 run crashed at author-line ~346K before the fix).

## Next candidates (still NOT mined, larger pools)
`matrix-org/synapse` (matrix homeserver), `signalapp/Signal-Server` (corporate-heavy),
`discourse/discourse` (forum), `flarum/flarum` (forum), `nodebb/NodeBB` (forum),
`flask-admin`? no. Remaining SMB: `freescout-helpdesk/freescout` (helpdesk),
`cachethq/cachet` (status page), `kimai/kimai` (mined), `kanboard/kanboard` (kanban),
`focalboard/focalboard` (kanban, archived), `appwrite/appwrite` (dev platform),
`nhost/nhost` (dev platform), `supabase/supabase` (dev platform), `pocketbase/pocketbase` (dev).
Also `nextcloud/desktop`, `nextcloud/android`, `owncloud/ocis` (not yet mined).
