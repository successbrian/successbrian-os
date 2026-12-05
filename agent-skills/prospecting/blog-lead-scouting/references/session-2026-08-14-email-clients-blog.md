# Session 2026-08-14 — Email clients + blog-platform batch (cron)

**Result: 59 net-new inserted.** 13 name dupes + 6 email dupes skipped. DB IDs: 237098605–237098663 (source='blog-scout', tags=ARRAY['blogger'], status='new').

## Repos harvested (--depth=200)

| Repo | Qualified | Category | Notes |
|------|-----------|----------|-------|
| mail-in-a-box/mailinabox | 27 | Self-hosted email server | Rich personal-email pool, best of the batch. ~all personal emails. |
| Automattic/jetpack | 26 | WordPress plugin (blog growth) | Heavy @automattic.com company-email density, but ~half personal emails net-new. |
| TryGhost/Ghost | 18 | Blog platform | ~50% @ghost.org company emails. Also contains misattributed name<->email pairs (see below). |
| roundcube/roundcubemail | 5 | Webmail client | Core-team dominated at depth=200 (Aleksander Machniak, Michal Stanke = known). |
| iredmail/iRedMail | 1 | Self-hosted email server | Founder only (Zhang Huangbin @iredmail.org). Small team. |
| hermanmartinus/bearblog | 1 | Minimalist blog platform | Solo founder (Herman Martinus). |

## Misattributed name<->email pairs found (git config collision)

In TryGhost/Ghost: `"Evan Hahn" <chris@chrisraible.com>` and `"Kevin Ansfield" <kevin@lookingsideways.co.uk>`.
These are a committer's git config using ANOTHER contributor's email (Chris Raible is a real separate
Ghost contributor with `chris@ghost.org`; `kevin@lookingsideways.co.uk` domain doesn't match "Ansfield").
Both dropped before insert. Detection heuristic: surname not a substring of email local-part AND the
domain stem matches a DIFFERENT candidate's surname in the same batch -> drop the pairing.
(Same class of bug as ai-lead-scout-github's "Trevor Manz <dylan@madisetti.me>" note.)

## Filter improvements applied this session (added to harvest.py)

- `BOT_DOMAIN` now also rejects `mailinator\.com`, `weblate\.` (prefix — catches weblate.<other-domain>
  translation bots like weblate@route2me.com), `\.corp\.`, `\.internal`.
- New `BOT_LOCAL_SUB` regex rejects local-parts containing `weblate|auto-fixer|scrutinizer|crowdsource|translation|translator`.
- `clean_name()` now also strips `@ Company` suffixes (split on '@') and `/`-delimited title suffixes.

## Category note

**Self-hosted email servers (mail-in-a-box) continue to be the richest blog-adjacent category** for
personal-email yield (27 qualified, near-zero dupe). WordPress-plugin repos (jetpack) are decent but
half company emails. Blog platforms themselves (Ghost) are ~50% company-email and carry misattribution
risk. Webmail clients (roundcube) are core-team-dominated at depth=200.
