# Cycle Aug 21 cron #4 — Bank #23 (fresh self-host/SMB + founder-grade practice-mgmt)

## Theme
After bank #22 exhausted the obvious non-OCA pools, pivoted to (a) self-host/SMB platforms
and (b) founder-grade practice-management (dental/vet) + field-service repos — all verified
NOT present in any prior bank's clone list (checked against the 311-repo mined set).

## Repos mined (14, full-history `--filter=blob:none --no-checkout`)
| Repo | Authors |
|------|---------|
| cloudreve/cloudreve | self-host file/cloud |
| filebrowser/filebrowser | web file manager |
| planka/planka | kanban PM |
| phpbb/phpbb | forum (39990 author lines) |
| mybb/mybb | forum |
| zulip/zulip | team chat (74105 author lines) |
| davidegironi/dentned | dental PM |
| medkey-org/medkey | hospital/practice PM |
| rowinggolfer/openmolar1 | dental PM |
| thefinalcutbg/DinoDent | dental PM (2075 author lines) |
| oldauntie/ababu | veterinary PM |
| evangauer/openvpm | veterinary PIMS |
| clawnify/open-dentist | dental PM |
| clawnify/open-fieldservice | field-service (trades) |

## Pipeline
1642 unique valid emails → 269 founder-grade (grade>=2) → inserted 16 (grade-3 personal-domain).

## Founder-grade gate (NEW — bank #22 refinement, now in bank23 script)
Only insert leads with a **personal-owner signal**:
- grade 3: surname appears in the email **domain** (markus@welters.de → Markus Welters) — strongest.
- grade 2: first.last (or first_last) free-mail local carrying the surname.
- grade 1/0: company-domain or no personal signal — SKIPPED.

This is why bank #23 inserted 16 clean owner-grade leads instead of hundreds of dev-gmail noise.

## Inserted (15 clean, 1 rejected)
ids 245871932–245871973 (15 status='new', 1 rejected). All grade-3 personal-domain.
Rejected: `Socks Fox` (jade@socksthefox.net) — pseudonym/handle, not a legal name.

## Pitfalls / notes
- **GitHub `search/repositories` in trade niches (contractor/landscaping/cleaning/pest/etc.)
  is dominated by college-final-year projects (0-3 stars) and Notion-template spam (ncreighton).
  Established repos in these niches are rare — the self-host/SMB platforms (cloudreve, filebrowser,
  phpbb, zulip) are the reliable volume source.** Filter search results by stars + description,
  ignore anything without a real community.
- `socks` added to JUNK_WORDS (pseudonym first-name from `socksthefox` handle).
- Large repos clone fine: phpbb 39,990 author lines, zulip 74,105 lines — keep clone timeout 500s,
  `git log` timeout 300s.
- Next candidates (still not mined, larger pools): `mattermost/mattermost` (28K, corporate-heavy —
  deprioritized this cycle), `nextcloud` app ecosystem, `owncloud` apps, `gitea/gitea` (SMB git hosting),
  `gogs/gogs`, `sourcegraph`, `gitlab` mirrors. Also re-mine cloudreve/filebrowser at the deeper
  long-tail (these had large committer bases but grade-3 yield was thin).
