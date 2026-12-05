---
name: github-fork-management
description: Use when forking a repo and splitting public vs private.
version: 1.0.0
author: Altair / SuccessBrianOS
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [github, fork, git, open-source, public-private-split, credentials]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# GitHub Fork Management

How to take an open-source repo, customize it, and publish the fork publicly WITHOUT
leaking private/alpha content — while keeping the sensitive layer in a separate private
repo. Learned from forking Hermes Agent into Altair and splitting SuccessBrian OS.

## When to use
- Forking an OSS project (agent framework, library) and adding your own modifications.
- Making a fork public while keeping your customizations / alpha private.
- Splitting "shareable patterns" from "private sauce" across public + private repos.

## Workflow
1. **Preserve local mods FIRST.** Before any `update`/`pull`, commit uncommitted local
   changes. An updater configured with `non_interactive_local_changes: stash` will
   silently discard them. `git status --short` first — if dirty, commit before touching
   anything else.
2. **Tag a baseline** at the upstream commit: `git tag <name>-baseline-YYYY-MM-DD`.
   This is the "upstream vs mine" reference line for selective cherry-picks later.
3. **Set the remotes convention**: `origin` = your fork, `upstream` = original.
   `git remote rename origin upstream` then `git remote add origin <your-fork>.git`.
4. **Split sensitive content into a SEPARATE private repo.** Create it
   (`gh repo create <name> --private`), init a fresh repo in /tmp, copy the files, commit,
   push. Never leave private content sitting in the repo that will go public.
5. **Remove sensitive content from history BEFORE going public** — see the pitfall below.
6. **Flip public**: `gh repo edit <repo> --visibility public`, then verify
   `gh repo view <repo> --json visibility,url`.

## Pitfalls
- **`git rm` does NOT remove content from history.** If sensitive content was ever
  committed, `git rm` + a new commit still leaves it reachable in git history, and a
  public repo exposes it. To truly purge: `git reset --hard <baseline-commit>` (drop the
  sensitive commit) then `git push --force`. Do this BEFORE `--visibility public`.
  Re-verify with `gh api repos/<owner>/<repo>/contents --jq '.[].name'`.
- **SSH keys only push/pull — repo CREATION needs the API.** A working SSH key
  ("Hi username!") is not enough to create a repo. You need either a PAT
  (`gh auth login --with-token`) or `gh repo create` after auth. Don't ask the user to
  "create the empty repo via web" if a token is available — the token does it.
- **A `repo`-scope PAT is full read/write to every repo.** Hand it over via
  `printf '%s\n' '<token>' | gh auth login --with-token` (stdin, never echo it into a
  command line or chat log), then `gh auth setup-git` so HTTPS pushes use the credential
  helper. The token itself should never be re-emitted in output.
- **Check the repo DESCRIPTION after splitting** — it may still reference content you
  moved out. `gh repo edit <repo> --description "..."`.

## Auth quick-reference
- **Verify SSH**: `ssh -T git@github.com` → "Hi <user>!" confirms. Add a key at
  github.com/settings/keys. Match a pasted fingerprint to a local key with
  `ssh-keygen -lf ~/.ssh/<key>.pub`.
- **PAT**: classic token, `repo` scope. `printf '%s\n' '<token>' | gh auth login --with-token`.
- **Find a forgotten username**: `gh api users/<candidate>` (returns login or 404), or
  read SSH public-key comments (`aiprofits@dealsdesk` often names the account), or
  `git config --global user.name`.

## References
- `references/successbrian-os-fork.md` — the concrete SuccessBrian OS split (public
  story vs private alpha), exact commands, and the origin-story framing decision.
