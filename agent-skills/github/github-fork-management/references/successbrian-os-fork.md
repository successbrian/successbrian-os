# SuccessBrian OS fork split — worked example (2026-09-14)

The concrete split produced this session, to copy when doing it again.

## Resulting 3-repo structure

| Repo | Visibility | Contents |
|------|-----------|----------|
| `successbrian/successbrian-os` | public | SBOS story + architecture (generalizable patterns only) |
| `successbrian/altair-senior-vp-agent` | public | Hermes Agent fork (6 mods) + portfolio README |
| `successbrian/altair-brain` | private | SOUL.md, skills, scripts (incl. liquidation radar) |

The live alpha (deal data, detector recipe) stays in PostgreSQL on K11-Alpha — never in
any repo.

## Exact command sequence used

```bash
# preserve pre-existing local mods before any update
git add <modified files> && git commit -m "local customizations"
git tag altair-baseline-2026-09-14          # upstream reference line

# remotes: origin = fork, upstream = original
git remote rename origin upstream
git remote add origin https://github.com/successbrian/<fork>.git
git push -u origin main && git push origin --tags

# split private layer into its own private repo
gh repo create altair-brain --private
cd /tmp && mkdir altair-brain && cd altair-brain && git init
cp -r <source>/altair/. . && git add -A && git commit -m "..."
git remote add origin https://github.com/successbrian/altair-brain.git
git push -u origin main

# purge the sensitive commit from fork history BEFORE making public
git reset --hard <baseline-commit>          # drops the altair/ add commit
git push origin main --force
gh repo edit successbrian/altair-senior-vp-agent --visibility public

# verify nothing private survived
gh api repos/successbrian/altair-senior-vp-agent/contents --jq '.[].name'
```

## Origin-story framing decision

User's instinct: "should I say I created it *based on* Paperclip OS?"

Answer: **no.** "Based on" implies code/design lineage that didn't exist (he couldn't
get Paperclip to run). The honest AND stronger framing: *"I tried Paperclip OS and
couldn't get it running reliably, so I built my own on top of Hermes."* Mention the
failed tool by name as the thing that didn't work — never as the thing you're "based on."
Also be precise: SBOS runs ON Hermes (forked), so don't claim a from-scratch framework.

## Alpha vs shareable split (what goes public vs private)

- SHARE: memory architecture (second brain: confidence/expiry/verification), the
  simple/complex orchestration boundary, graph-not-tree modeling, own-the-hardware lesson.
- PRIVATE: liquidation radar + its signals data + detector recipe, enrichment scraping
  techniques, lead data, business schemas, SOUL.md schedule/revenue, Tailscale IPs, emails.
