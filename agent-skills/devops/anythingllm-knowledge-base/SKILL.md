---
name: anythingllm-knowledge-base
description: Push decisions to AnythingLLM on session end.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# AnythingLLM Knowledge Base Integration

## Purpose
AnythingLLM is Brian's persistent knowledge base. All business intelligence, system documentation, and decisions flow through it so the entire AI team stays aligned. Running on K11 Alpha at `http://localhost:3000`.

## Core Principle
**Write to AnythingLLM FIRST, SKILL.md second.** If a decision is made, a system is specced, a workflow is built, or a business model is defined — document it in AnythingLLM immediately. Skills are the how. AnythingLLM is the why and what.

## Workspaces (existing as of Aug 2026)

| Workspace | Slug | Purpose |
|---|---|---|
| Agent Ecosystem | agent-ecosystem | Hermes agents, A2A protocols |
| Content & SEO | content-seo | Keyword strategy, content planning |
| ContactFlowCRM | contactflowcrm | CRM pipeline architecture |
| CryptoStreemz | cryptostreemz | MLM skin |
| DealsDesk | dealsdesk | Hardware deals, arbitrage |
| GotBackup | gotbackup | Got Backup business |
| Hardware Fleet | hardware-fleet | Node specs, maintenance |
| Infrastructure & Nodes | infrastructure-nodes | Infra/hardware |
| Oliabo Campaign | oliabo-campaign | Oliabo campaigns |
| Oliabo Lead Gen | oliabo-lead-gen | Oliabo lead generation |
| Oliabo Monolith | oliabo-monolith | Oliabo comprehensive |
| People Pipeline | people-pipeline | Lead enrichment/scoring |
| Personal Finance | personal-finance | Brian's finances |
| Real Estate | real-estate | Real estate investing |
| TrafficStreemz | trafficstreemz | Traffic acquisition skin |

## Always-Updated Workspaces (create if missing)

### SBOS Tools & Services — slug: `sbos-tools-services`
System prompt: "You are an expert on the SuccessBrian OS toolchain. Answer questions about Twilio, TidyCal, Systeme.io, Hiro.fm, n8n, A2A hub, Postgres, SearXNG, and all infrastructure. Include account IDs, connection details, and operational notes."

Documents to always keep current:
- Twilio account SID, phone numbers, monthly costs
- TidyCal booking link and meeting types
- Systeme.io usage and connected properties
- Hiro.fm connection and voice configurations
- n8n VPS URL and workflow inventory
- A2A hub agents and their roles
- Postgres databases and what they hold
- All API keys and connection strings (redacted)

### Rural Freeze Prep — slug: `rural-freeze-prep`
System prompt: "You are an expert on the Rural Freeze Prep plumber dispatch network. Answer questions about the business model, plumber tiers, booking flow, route optimization, referral system, and operational procedures."

Documents to always keep current:
- Business model (Standard $150/apt, Premium $497/mo)
- Plumber tier details and exclusivity terms
- Booking flow (customer self-serve via site)
- Route optimization engine
- Referral bounty system ($25/job to pastors/orgs/customers)
- All specced documents (strategy, contractor agreement, etc.)

### Got Backup — slug: `gotbackup` (already exists)
Keep populated with current pricing, marketing copy, affiliate terms.

### Oliabo Monolith — slug: `oliabo-monolith` (already exists)
Keep populated with current campaign specs, geographic targeting, affiliate structure.

## Push Document to Workspace (Python)

Use this exact pattern to push any markdown document to an AnythingLLM workspace:

```python
import sqlite3, json

DB = '/home/successbrian/anything-llm/storage/anythingllm.db'
DOC_PATH = '/tmp/doc-to-push.json'  # path to the doc JSON file

# Create doc JSON with this structure:
# {
#   "id": "unique-doc-id-v1",
#   "title": "Document Title",
#   "docAuthor": "Altair AI",
#   "description": "Brief description",
#   "docSource": "source",
#   "chunkSource": "category",
#   "published": True,
#   "wordCount": N,
#   "pageContent": "FULL TEXT HERE"
# }

conn = sqlite3.connect(DB)
cur = conn.cursor()
cur.execute("SELECT id FROM workspaces WHERE slug = ?", (workspace_slug,))
ws_id = cur.fetchone()[0]

cur.execute("SELECT id FROM workspace_documents WHERE docId = ?", (doc['id'],))
if cur.fetchone():
    print("Already exists, skipping")
else:
    cur.execute("""
        INSERT INTO workspace_documents
        (docId, filename, docpath, workspaceId, metadata, pinned, watched)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (doc['id'], f"{doc['id']}.json",
          f"/storage/documents/custom-documents/{doc['id']}.json",
          ws_id, json.dumps({'title': doc['title']}), 0, 0))
    conn.commit()
    print(f"Inserted into workspace {ws_id}")

conn.close()

# Then copy the doc file:
import shutil
shutil.copy(DOC_PATH, f'/home/successbrian/anything-llm/storage/documents/custom-documents/{doc["id"]}.json')
```

## Push Document to Workspace (Shell)

```bash
# 1. Write doc JSON to /tmp/
# 2. Insert into DB
python3 << 'PYEOF'
import sqlite3, json, shutil, sys
db = '/home/successbrian/anything-llm/storage/anythingllm.db'
doc_path = sys.argv[1]
slug = sys.argv[2]
with open(doc_path) as f: doc = json.load(f)
conn = sqlite3.connect(db); cur = conn.cursor()
cur.execute("SELECT id FROM workspaces WHERE slug = ?", (slug,))
ws_id = cur.fetchone()[0]
cur.execute("SELECT id FROM workspace_documents WHERE docId = ?", (doc['id'],))
if cur.fetchone(): print("Exists")
else:
    cur.execute("INSERT INTO workspace_documents (docId,filename,docpath,workspaceId,metadata,pinned,watched) VALUES (?,?,?,?,?,?,?)",
        (doc['id'], f"{doc['id']}.json", f"/storage/documents/custom-documents/{doc['id']}.json",
         ws_id, json.dumps({'title': doc['title']}), 0, 0))
    conn.commit(); print(f"Done workspace {ws_id}")
conn.close()
shutil.copy(doc_path, f'/home/successbrian/anything-llm/storage/documents/custom-documents/{doc["id"]}.json')
PYEOF
```

## Health Check
```bash
curl -s -o /dev/null -w '%{http_code}' http://localhost:3000/api/health 2>/dev/null || echo "FAIL"
```
**⚠️ PITFALL (Sep 19 2026):** `/api/health` returns HTML (default page), NOT JSON `{"ok": true}`. Grepping for "ok" always FAILS even when the server is healthy. **Fix:** Check the HTTP status code (`200` = UP). Also verify the process is running: `ps aux | grep anything-llm | grep -v grep`. If DOWN: `sudo systemctl restart anythingllm`

## Service Management
- Service name: `anythingllm.service`
- Status: `systemctl status anythingllm`
- Restart: `sudo systemctl restart anythingllm`
- Running as: `successbrian` user
- PID: 34339 (check with `ps aux | grep anything-llm`)
- Listen port: 3000

## Standard Operating Procedure

### Session End Broadcast (MANDATORY)
When session ends, push to AnythingLLM before doing anything else:
1. Write a dream to `altair.agent_dreams` (DB)
2. Broadcast to `altair.knowledge_bridge` (DB)
3. **Push key decisions to appropriate AnythingLLM workspace** (see below)
4. If new business build discussed → push to that workspace
5. If system architecture decided → push to SBOS Tools & Services
6. If agent behavior changed → push to Agent Ecosystem

**Workspace routing by topic:**
- Rural Freeze Prep / plumber dispatch / pastor referrals → `rural-freeze-prep`
- Got Backup → `gotbackup`
- Oliabo campaigns → `oliabo-monolith`
- Twilio / TidyCal / Systeme.io / Hiro.fm / n8n → `sbos-tools-services`
- Agent protocols / A2A changes → `agent-ecosystem`
- Hardware / nodes → `infrastructure-nodes`

**To push a session summary:**
1. Write the session summary as markdown text
2. Build a doc JSON with id = `session-{YYYYMMDD}-{HHMM}` and pageContent = the summary
3. Insert into workspace via Python script above
4. Copy file to storage directory

### Heartbeat Operations
During heartbeats, if significant findings:
- New business opportunity discovered → push to relevant workspace
- System architecture decision → push to SBOS Tools & Services
- Business model change → push to that business workspace

### On-Demand Documentation
When Brian asks "can you document that" or "write that up":
1. Build the document/content
2. Push to appropriate AnythingLLM workspace immediately
3. Then write the skill if it's a recurring workflow

## Document Format for AnythingLLM

Always write documents in clear markdown with:
- Header: Document title, date, purpose
- Sections: Numbered, scannable
- Decisions made: Highlighted
- Pending items: Listed
- Owner: Who is responsible

## Connection Security
AnythingLLM runs on K11 Alpha internal network. API calls must be from localhost or within VPN. Never expose the API port externally without auth.
