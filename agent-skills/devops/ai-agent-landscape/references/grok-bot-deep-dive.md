# Grok Bot Deep Dive — Source Notes

Extracted from: **"A deep dive into Grok Bot"** by Flavio Copes (flaviocopes.com/grok-bot/)
Published: Aug 22, 2026 | Updated: Aug 26, 2026

## What Grok Bot Is

xAI's commercial product for creating persistent AI teammates. **Not open source.** No "Open Bot" or open-source clone exists.

**Bot components:**
- Name + defined job
- Own conversation & memory
- Access to applications via plugins or browser
- Files on persistent cloud computer
- Skills = reusable workflows
- Routines = scheduled/event-triggered skills
- Approval rules for consequential actions

**Key architectural fact:** One managed Linux VM per **USER**, not per Bot. All user's Bots share files, cookies, sessions, credentials. Each Bot gets its own "screen" for parallel operation, but they share the underlying environment. **Two Bots are NOT separate security boundaries.**

**Persistence:** Cloud computer survives sessions, updates, recovery. Browser logins can stay active. Files under `/workspace` are durable; temp dirs, installed packages, uncommitted state may disappear. Treat as managed work computer, not archive.

## Access & Pricing (Beta, Aug 2026)

| Plan | Monthly Cost | Includes Grok Bot? |
|------|--------------|-------------------|
| SuperGrok Heavy | $300 | Yes |
| SuperGrok Plus | (varies) | Yes |
| Cursor Ultra | $200 | Yes |
| Cursor Pro+ | (varies) | Yes |
| Cursor Teams Standard | $120/seat | Yes |
| Cursor Teams Premium | (varies) | Yes |
| **Cursor Pro (plain)** | — | **NO** |
| One-time trial (everyone else) | 7-day usage credit, non-restorable | Limited |

**Usage:** Weekly allowance + on-demand top-ups. If both Cursor & SuperGrok subs, uses account with larger allowance.

## Platforms

- **Desktop:** macOS, Windows only. **No Linux desktop app** (cloud computer runs Linux)
- **Mobile:** iPhone iOS 18+. **No Android, no iPad**
- iPhone app: message Bot, dictate, attach files, watch shared computer, take over interactions
- Desktop required for: editing routines, testing/deleting routines, reviewing run history, teaching browser workflows

## Bot Workflow (Recommended)

```
one-time task → corrected task → saved skill → tested routine
```

1. Ask Bot to perform job once
2. Watch, check: right sources? missed filters? right save location? facts vs assumptions? stopped before external action? evidence traceable? handled source failure?
3. Correct the **process**, not just output
4. Save as skill (purpose, inputs, source priority, exact workflow, validation, output, failure behavior, approval boundaries, examples)
5. Put skill on routine (schedule or event trigger)
6. Test manually before trusting schedule

## Approval Model

- Approvals for: sending, publishing, purchasing, deletion, permission changes, production changes, legal terms
- "Allow once" while workflow is new
- "Always allow" only after exact action/scope/failure behavior defined
- Require-approval rule beats always-allow when both match
- **Avoid broad rules** like "always allow browser actions" — browser is a route to every capability in signed-in session

## Security Checklist (Before Real Work)

1. Dedicated account per application when supported
2. Smallest useful role (read-only for monitoring)
3. Plugins > visual browser automation
4. Passwords/codes via secure takeover flow (never paste in chat)
5. High-risk actions on approval
6. Require evidence after every external action
7. Review shared browser sessions & CLI credentials
8. Clean up computer separately when project ends (deleting Bot doesn't remove files/sessions from shared computer)
9. Review privacy terms for regulated/confidential/customer data

## Comparison Excerpts from Article

### Grok Bot vs Hermes Agent
> "Hermes Agent is an open-source agent built by Nous Research. Its Bot Mode is the closest direct comparison to Grok Bot. It turns agent profiles into named Bots. Each Bot can have its own role, model, memory, skills, credentials, routines, and persistent chat. Bots can coordinate through group chats.
> 
> The architecture is different. Grok Bot gives every user one managed computer shared by all their Bots. Hermes lets you run agent backends locally, in Docker, over SSH, or through cloud backends such as Daytona and Modal. You can also assign different models and providers to different Bots.
> 
> A Hermes profile separates configuration, memory, skills, credentials, and chat history. The file and process boundary still depends on how you configure its terminal backend and working directory.
> 
> **Use Hermes when you want the named-Bot model with self-hosting, model choice, and control over where the work runs. Use Grok Bot when you want xAI to manage the computer and package the whole experience for you.**"

### Grok Bot vs OpenClaw
> "OpenClaw is another do-it-yourself comparison. It is an open personal assistant that runs on your devices, can keep memory, use tools, and control browsers. Its browser documentation supports an isolated browser profile or an existing signed-in Chrome session.
> 
> You choose the models and infrastructure. You also own the gateway, updates, credentials, network exposure, permissions, and incident response.
> 
> Grok Bot trades that control for a managed experience.
> 
> **If you want to tune every part and are comfortable securing it, OpenClaw is more flexible. If you want the persistent-computer pattern packaged as a product, Grok Bot is easier to start.**"

### Grok Bot vs Claude Code
> "Claude Code is a coding agent built around a codebase, whether you run it in the terminal, an IDE, or the cloud. It is the better-shaped tool when the main job is understanding a repository, editing files, running tests, and producing a code change.
> 
> Grok Bot becomes interesting when the job begins outside the repository: check several dashboards, reproduce a browser problem, compare customer reports, update a draft, and then ask a coding agent to prepare a fix.
> 
> The two can also work together. The operations Bot finds and documents the problem. A coding agent changes the code. A person reviews and merges it."

### When Grok Bot Is Wrong Tool
1. **Deterministic jobs** → write a script / use n8n / Zapier
2. **Hard real-time** → not a low-latency event processor
3. **Separate trust zones** → Bots share a computer; need separate accounts for isolation
4. **Model control essential** → no model picker, fixed set with auto failover
5. **Vague high-stakes autonomy** → gather info & prepare decision; authority behind narrow approval

## Best Use Case Properties (7)

1. Happens repeatedly
2. Crosses several applications/websites
3. Needs judgment, not only fixed transformation
4. Benefits from persistent logins & files
5. Produces reviewable artifact
6. Most steps safe without approval
7. Risky final step separable & approvable

**Clearest example:** Operational review — Bot checks sources on schedule, notices changes, reconciles conflicts, saves evidence, prepares short decision list. Bot handles search/copy/compare/organize. Person handles priorities & irreversible actions.