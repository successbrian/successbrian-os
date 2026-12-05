# agent-skills — the single home for all SBOS agent skills

**Brian's ruling (2026-12-05 09:54 CST): ALL agent skills for the ecosystem live in ONE directory — this one (`successbrian-os/agent-skills/`).** Both agents — Altair (Sr VP, Hermes fork) and the CEO agent (Meghan, OpenClaw fork) — and every spun-up agent (all Hermes profiles, OpenClaw subagents) FIND existing skills here and WRITE new skills here. No other skills directory is canonical.

Consolidated 2026-12-05 from: Altair's profile library (`~/.hermes/profiles/altair/skills/`), the Hermes-global set (`~/.hermes/skills/`), and Meghan's OpenClaw skill (`~/.openclaw/skills/`, the here-now skill — its copies in both libraries were byte-identical, so one canonical copy is kept). Full pre-consolidation backups of every source location: `~/backups/agent-skills-consolidation-2026-12-05/` on alpha. Curation findings (duplicates, stale skills, drift) are in `FLAGS.md` in this directory — findings for Brian, not actions taken.

## Operating principle — the general law (Brian's ruling, 2026-12-05 10:12 CST)

**All surfaces run Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram. And ALL processes write tasks, not just skills — so the Sonic process returns a response as quickly as possible.**

Every process on Sonic decomposes its work into written tasks routed to Einstein (judgment/deep verification), Sonic (high-context ~65K work), and Morpheus/Penny (lower-context bulk, scaled horizontally) instead of grinding inline on the single-slot Sonic. Sonic's job: decompose, dispatch, integrate, respond fast. The canonical protocol is the `task-delegation` skill in this library; every skill with an executable procedure carries the standard delegation block pointing at it (479 skills upgraded; 17 judged pure-reference and listed in FLAGS.md).

## Layout

- **Category / skill directories** — the library proper (copied as-is from Altair's library, which already organized skills under category dirs like `devops/`, `enrichment/`, `monitoring/`, plus top-level skill dirs). 497 `SKILL.md` files, 118 top-level entries, ~61 MB.
- **`task-delegation/`** — the canonical delegation protocol (see above).
- **`loose/`** — loose root files from Altair's library that were not skill directories (notes, a script, write-protocol memos), preserved so nothing is lost.
- **`loose/variants/`** — 14 category directories where the Hermes-global copy of a category differed from Altair's. Altair's version is canonical in the main tree; the global variants are preserved here with their `SKILL.md` files renamed to `SKILL.variant.md` so no loader discovers them twice.
- No hermes-only or openclaw-only pockets were needed: one flat library serves both frameworks.

## How each framework is wired here

### Hermes (Altair + all profiles) — code patch in the fork

The live checkout (`~/.hermes/hermes-agent`, editable install; the same patch was applied to the `~/altair-senior-vp-agent` clone):

- `hermes_constants.py` — new `get_shared_skills_dir()`: returns `$SBOS_AGENT_SKILLS_DIR` or `~/successbrian-os/agent-skills`.
- `agent/skill_utils.py` — `_with_shared_dir()` wraps every return path of `get_external_skills_dirs()`, so the shared library is in EVERY profile's skill search path (present and future profiles alike — it is code, not per-profile config), in addition to the profile-local dir and any configured `skills.external_dirs`.
- `tools/skill_manager_tool.py` — `_resolve_skill_dir()` (the create path) now targets the shared library via `_shared_skills_dir_or_local()`, so a skill created by any agent on any profile lands here and is visible to all; the create-result path display was made root-tolerant (`_display_rel_path`).

Profile-local skills dirs still exist and are still searched (local first) — nothing was deleted or renamed there; each profile's unique local skills keep working. Upstream bundled skills still seed into new profiles from the fork checkout's own `skills/` dir (framework stock, not ecosystem skills). The Hermes skills-hub install path (`tools/skills_hub.py`) still installs catalog skills profile-locally — flagged in FLAGS.md.

### OpenClaw (Meghan + subagents) — symlink + one config limit

- `~/.openclaw/skills` is now a **symlink** to this directory (the original dir, holding only here-now, was renamed to `~/.openclaw/skills.bak-2026-12-05`, not deleted). The managed skills root therefore IS the shared library: finds and Skill Workshop writes land here.
- `openclaw.json` → `skills.limits.maxSkillsLoadedPerSource: 2000` (default 200): the shipped loader caps each source at 200 skills, which silently hid ~300 of this library's skills from Meghan. Raised so the whole library loads. OpenClaw's prompt-catalog budget (`skills.limits.maxSkillsPromptChars`, default) still applies by design — descriptions drop and the advertised list truncates with a pointer to `openclaw skills check`, the same trade Hermes makes with compact categories; every loaded skill remains discoverable via `openclaw skills list` / `info` and loadable on demand.
- Subagents inherit the gateway's skill set: skills are a gateway-level property (one managed root, snapshot taken per session at start; the watcher bumps the snapshot on SKILL.md changes), and subagents run as sessions of the same gateway/agent — verified in the bundled docs (`docs/tools/skills.md`, "Snapshots and refresh") and by the single `managedSkillsDir` reported for the gateway.

## DeepSeek cloud removal (Brian's ruling, 2026-12-05 09:59 CST)

Applied to this library (sources survive only in the dated backup): the `deepseek` and `deepseek-standing-order` skills and `enrichment-model-constraints` were NOT carried in (removed per ruling); ~55 skill bodies were scrubbed of DeepSeek-cloud instructions (routing tables, balance gates, key handling, provider chains) and rewritten to the Sonic-only pattern; 36 log-accumulated skills carry a Sonic-only banner retiring their DeepSeek-cloud material. Local DeepSeek-derived models (Einstein/REAP via Colibri, local R1 ladders) are untouched, as are purely historical mentions — all detailed in FLAGS.md, including other cloud lanes (Groq, b.ai, Kilo, OpenRouter) flagged untouched for Brian's review.
