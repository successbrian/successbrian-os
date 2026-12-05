---
name: agent-fork-ownership
description: "Use when forking, publishing, or updating an agent fork."
version: 1.0.0
author: Altair / SuccessBrianOS
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [github, fork, agent, customization, selective-update, publishing]
    related_skills: [github-auth, github-repo-management, knowledge-organization]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Agent Fork Ownership

How Altair owns, publishes, and evolves a customized fork of an agent framework
(Hermes Agent, etc.) on Brian's GitHub. Covers the mechanics (fork, baseline tag,
remote wiring, preserving local modifications) and the policy (selective updates,
what to share vs. keep as alpha).

## When to use

- Forking the agent framework and pushing it to Brian's GitHub.
- Preserving local modifications that an update would otherwise stash/lose.
- Deciding what to publish publicly vs. keep private.
- Running the selective-update cycle (review upstream, cherry-pick what helps).

## One-time facts (this box)

- Agent code: `/home/successbrian/.hermes/hermes-agent/` (git repo).
- `upstream` remote = NousResearch/hermes-agent (the framework).
- `origin` remote = successbrian/altair-senior-vp-agent (PUBLIC fork as of Sep 2026 — the
  public Sr VP Agent repo; keep personal wiring/alpha out of it).
- GitHub: username `successbrian` (Brian Lathe); email privacy is ON (gh shows
  no-public-email), so commit attribution uses the noreply address — see Pitfalls.
- Auth: gh CLI (PAT via `gh auth login --with-token`) + SSH key `~/.ssh/id_ed25519`
  (comment `successbrian@K11-ALPHA`, authorized on GitHub).

## Fork + publish workflow (proven 2026-09-14)

1. Tag the current upstream commit as the baseline BEFORE touching anything:
   `git tag altair-baseline-YYYY-MM-DD`
2. Preserve existing local modifications BEFORE any update — a dirty working tree is at
   risk of being stashed/lost. Commit it first:
   `git add <modified> && git commit -m "altair: local customizations (...)"`
3. Rewire remotes to the standard fork convention (upstream = framework, origin = fork):
   `git remote rename origin upstream`
   `git remote add origin https://github.com/<user>/<fork-repo>.git`
4. Push full history + tags (keeps the upstream reference for future cherry-picks):
   `git push -u origin main && git push origin --tags`
5. Add the customization layer (skills/scripts/SOUL.md) as a subdirectory, commit, push.

## Selective-update policy (Brian directive 2026-09-14)

- STOP automated upgrades. `hermes update` is manual-only; never run it blindly.
- Review upstream: `git fetch upstream && git log HEAD..upstream/main`.
- Cherry-pick ONLY commits that advance the ecosystem; skip irrelevant ones.
- Watch other agentic harnesses (Claude Code, Codex, OpenClaw, etc.) weekly for useful
  capabilities. (cron: `agentic-watch-weekly`, job 05e21af3ba51.)

## What to share vs. keep (critical strategic rule)

When Brian asks "what should I publish publicly?", apply this three-way split:

- IDEAS (the thesis, "why this matters") — share freely. This builds reputation.
- ALPHA (detector/methodology: signal thresholds, ticker watchlists, trigger sequences)
  — keep PRIVATE. Sharing it hands well-funded competitors your edge; they front-run you.
- DATA (what the system has already found: signals, leads, prices) — keep PRIVATE, always.
  It is current intel, not a demonstration.
- GENERIC capability (memory architecture, orchestration patterns) — share as open
  source; it is reusable and leaks no market alpha.

## Pitfalls

- Repos are created only via API (`gh repo create` or the web UI); SSH alone cannot
  create one — it can only push to a repo that already exists.
- All SSH keys returning "Permission denied (publickey)" means the keys are not
  registered on the GitHub account. Fix = add the `.pub` to github.com/settings/keys,
  NOT a local issue.
- The default git identity here is `SuccessBrian <successbrian@example.com>` (placeholder
  email) — not the real account, so commits don't attribute to GitHub. FIX: set the
  repo-local identity to the GitHub noreply address. Get the numeric id via
  `gh api user --jq '.id'`, then `git config user.email "<id>+successbrian@users.noreply.github.com"`
  (e.g. `21373599+successbrian@users.noreply.github.com`) and `git config user.name "Brian Lathe"`.
- **Commit only YOUR files.** `git add <specific paths>` — never `git add -A`. The working
  tree often carries unrelated in-flight edits (e.g. a rebranding pass across cli.py /
  banner.py / tests) that must not ride along with your feature commit.
- Before any public push, run a secrets audit: grep the tree for `ghp_`/`sk-`/`github_pat_`,
  internal IPs (100.x, 10.x), hostnames, and real emails. Only the MIT framework core is
  safe to expose; SOUL.md, topology, and revenue figures are not.

## Modifying the fork (adding a config flag + runtime hook)

Pattern proven Sep 2026 (snappy-intake): add a config flag to `hermes_cli/config_defaults.py`
under the right section (default off so other profiles are unaffected), then add a runtime
hook at the single entry point. For the agent turn, that entry point is the
`run_conversation` forwarder in `run_agent.py` (forwards to `agent.conversation_loop`).
Wrap the hook in try/except so any failure falls through to the normal path. Verify with
`python3 -c "import ast; ast.parse(open('run_agent.py').read())"` plus a functional test
against a temp `get_hermes_home()` (redirect it to a temp `Path`, not a str — `str / str`
raises TypeError). The `reasoning_effort` knob (none|minimal|low|medium|high|xhigh|max|ultra)
lives under `agent.reasoning_effort` (front-end), `delegation.reasoning_effort` (subagents),
and `model.reasoning_effort`; set via `hermes config set`, never hand-edit config.yaml.

Code changes take effect on agent **RESTART, not reinstall**: the install is editable
(`__editable__.hermes_agent-*.pth` in site-packages), so a running process holds the old
code in memory. Config changes via `hermes config set` are read at startup too, so they also
need a restart to affect a live session — "is this running now locally?" is almost always
"no, restart first."

## References

- `references/github-credential-discovery.md` — how to find GitHub auth on this box when
  it looks like there is none.
- `references/hermes-fork-modification.md` — the `snappy_ack` hook specifics, per-agent fork
  repo plan, and the two-box runtime split (Altair portable / Lyra home).
