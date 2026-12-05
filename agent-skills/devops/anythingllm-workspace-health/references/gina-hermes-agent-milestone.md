# Gina's Hermes Agent Milestone Plan (Sep 6 2026)

## Milestone Concept
**Reward**: Gina gets her own dedicated Hermes Agent instance on Telegram (24/7 access)
**Qualification**: Recruit 5 people/week for 4 consecutive weeks = 20 quality recruits

## Definition of "Recruit"
- Person signs up as free lead on TrafficStreemz.com via Gina's referral link (UTM tracked)
- AND expresses interest in Zilara, Got Backup, or Gotta Have Traffic
- AND provides valid contact info for follow-up

## Hermes Agent Specifications (If Earned)

### Platform
- Telegram bot (dedicated chat with Gina)
- Always available - no session limits
- Private - only Gina and Brian/Altair have access

### CAPABILITIES (Allowed)

| Category | Specific Functions |
|----------|-------------------|
| Lead Management | Track leads, follow-up reminders, status updates, pipeline view |
| **CRM Operations** | **Add/edit leads to Gina's CRM** (name, contact info, social media profiles, tags, notes, source, interest level) via approved API only |
| Content Support | Content calendar, posting schedule, script templates, hashtag suggestions |
| Commission Tracking | Monitor earnings, BV status, matrix position, payout projections |
| Knowledge Reference | SOP lookup, product details (Zilara/Got Backup/GHT), compensation plan FAQs |
| Translation | Tagalog ↔ English for scripts, messages, team communication |
| Accountability | Daily/weekly goal setting, progress check-ins, streak tracking |
| Reporting | Weekly performance summaries, lead source breakdown, conversion rates |
| Scheduling | Reminder setting, calendar management, appointment scheduling |
| Communication | Draft messages for downline, team broadcasts, escalation templates |

### RESTRICTIONS (Explicitly Disabled)

| Restriction | Reason |
|-------------|--------|
| NO CODING | Cannot write, debug, or deploy code (Python, JS, SQL, HTML, CSS, etc.) |
| NO TERMINAL/COMMAND LINE | Cannot execute shell commands, SSH, or system operations |
| NO FILE SYSTEM WRITE | Cannot create, modify, or delete files on the server |
| NO DATABASE DIRECT ACCESS | Cannot run raw SQL queries or modify database records directly |
| NO API KEY MANAGEMENT | Cannot view, create, or rotate API keys/secrets |
| NO INFRASTRUCTURE CHANGES | Cannot modify Hermes config, systemd services, cron jobs, nginx, DNS |
| NO DEPLOYMENT | Cannot deploy code, containers, or services to any environment |
| NO GIT OPERATIONS | Cannot clone, commit, push, merge, or manage repositories |
| NO AGENT ORCHESTRATION | Cannot spawn, manage, or configure other agents |
| NO FINANCIAL TRANSACTIONS | Cannot initiate payments, transfers, or crypto transactions |
| NO EMAIL SENDING | Cannot send emails directly (can only draft for Gina to send) |
| NO EXTERNAL API CALLS (Arbitrary) | Cannot make arbitrary HTTP requests to external services |
| NO MODEL CONFIGURATION | Cannot change LLM models, temperature, system prompts, or routing |
| NO SKILL MANAGEMENT | Cannot create, modify, or delete skills |

### CRM Access Specification (Allowed Exception)

| Aspect | Detail |
|--------|--------|
| Access Method | Dedicated REST API endpoint created for Gina's agent |
| Scope | Gina's personal CRM only (not shared databases) |
| Operations | `POST /leads` (create), `PATCH /leads/{id}` (update), `GET /leads` (list/filter) |
| Fields | Name, phone, email, social_media_handles (FB, TikTok, IG, WA), source, tags, notes, interest_level, business_interest (zilara/gotbackup/gotta-have-traffic), language_preference, status, follow_up_date |
| Authentication | Service account token managed by Brian/Altair (not visible to agent) |
| Rate Limits | Reasonable limits (e.g., 100 req/min) |
| Audit Trail | All CRM writes logged with timestamp, agent_id, operation_type |

### ESCALATION RULE: "Ask Brian Lathe"

**If Gina's agent encounters a request it cannot fulfill due to restrictions, it MUST:**

1. Acknowledge the limitation clearly to Gina
2. Explain WHY it cannot perform the requested action (cite the specific restriction)
3. Offer alternatives within its allowed capabilities
4. Escalate to Brian Lathe with a structured request if Gina wants to proceed

#### Escalation Format (Agent → Brian via Telegram):
```
🚨 ESCALATION REQUEST from Gina's Agent

**Requested Action:** [What Gina asked for]
**Restriction Blocking:** [Specific restriction from list above]
**Business Justification:** [Why Gina needs this]
**Proposed Alternative:** [What agent CAN do instead]
**Urgency:** [Low/Medium/High]
**Gina's Input:** [Direct quote or summary from Gina]

**Options for Brian:**
1. Approve & grant temporary exception (specify scope/duration)
2. Approve & build proper capability into agent (future enhancement)
3. Deny - explain reasoning to Gina
4. Defer - handle manually this time, revisit for future
```

#### Examples of When to Escalate:
| Gina Asks For... | Restriction | Escalation Required? |
|------------------|-------------|---------------------|
| "Create a landing page" | No coding, no deployment | YES |
| "Export all leads to CSV" | No file system write | YES (agent can offer filtered view in chat) |
| "Send email to my downline" | No email sending | YES (agent can draft, Gina sends) |
| "Check Zilara API directly" | No arbitrary API calls | YES |
| "Add a new skill to my agent" | No skill management | YES |
| "Run a database query" | No direct DB access | YES |
| "Schedule a daily cron job" | No cronjob toolset | YES |
| "Fix a bug in my CRM" | No coding, no terminal | YES |

#### What Agent CAN Do Instead (Common Alternatives):
| Blocked Request | Agent's Alternative |
|-----------------|---------------------|
| Create landing page | Provide copy/template for Gina to use in existing tools |
| Export CSV | Display formatted table in chat, Gina copies manually |
| Send email | Draft full email text, Gina sends from her client |
| Direct API call | Guide Gina through manual steps with screenshots |
| Add skill | Document the need for Brian's review |
| DB query | Use CRM API (allowed) to filter/search leads |
| Cron job | Set daily reminder in Gina's calendar via agent |

## Tracking & Verification

### Lead Source Verification
All recruits must come through Gina's unique UTM parameters:
- `?src=tt_tagalog_gina` (TikTok Tagalog)
- `?src=tt_english_gina` (TikTok English - future)
- `?src=fb_gina` (Facebook)
- `?src=wa_gina` (WhatsApp)

### Weekly Review Process
- **Monday 9 AM PH Time**: Altair pulls lead data for previous week
- **Verification**: Cross-reference with TrafficStreemz dashboard
- **Report**: Sent to Brian with pass/fail status
- **Streak Counter**: Resets to 0 if any week < 5 recruits

## Implementation Steps (Post-Qualification)
1. Create Hermes profile for Gina (e.g., `gina-agent` profile)
2. Configure Telegram gateway for her dedicated bot
3. Build CRM API endpoint for Gina's agent (Brian/Altair task)
4. Load operational skills only (gotbackup-lead-finding-heartbeat adapted, trafficstreemz SOPs, zilara product knowledge, coaching skills)
5. Configure restrictions at profile level (disable terminal, code_exec, delegation, cronjob, skill_manage, patch/write_file for system paths)
6. Configure allowed toolsets: web (search), file (read-only), memory (read/write), custom CRM skill
7. Program escalation behavior into agent's system prompt
8. Set up data sharing with Altair for huddle sync (read-only lead metrics)
9. Test end-to-end with Gina before handoff