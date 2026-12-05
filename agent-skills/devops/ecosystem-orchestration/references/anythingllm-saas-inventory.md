# AnythingLLM SaaS Product Inventory — Jul 29, 2026

Mined from AnythingLLM SQLite database at `/home/successbrian/anything-llm/server/storage/anythingllm.db`.

## Key Workspaces

| ID | Name | Docs | Status | Notes |
|----|------|------|--------|-------|
| 1 | CryptoStreemz | 3 | Pre-launch | Crypto streaming platform. Team: Manager → Coder + 3 Specialists. June 1 launch target. |
| 2 | ContactFlowCRM | 3 | Pre-launch | CRM platform. Team: Manager → Coder + 3 Specialists. Sister product to CryptoStreemz. |
| 7 | DealsDesk | 71 | LIVE | Deal-finding + flip-intelligence SaaS. Site at successbrianvps.com. Has API, pricing DB, scam detection. Team: Manager → 7 specialists (Coder, QA, Marketing, AI Inference, Gaming Builds, PC Builds, Marketing Researcher). |
| 8 | Agent Ecosystem | 410 | Active | Infrastructure knowledge. Business plans, build opportunities, fleet inventory, GPU compatibility. |

## Pre-Launch Products

### ContactFlowCRM (ws2)
- CRM platform — one of two flagship products
- Status: Pre-launch, June 1 target
- Companion to CryptoStreemz
- Has: Manager agent, Coder specialist, 3 unnamed specialists

### CryptoStreemz (ws1)
- Crypto streaming platform
- Status: Pre-launch, June 1 target
- Companion to ContactFlowCRM
- Has: Manager agent, Coder specialist, 3 unnamed specialists

### DealsDesk (ws7) — Most Developed
- Deal-finding + flip-intelligence SaaS platform
- Live at successbrianvps.com
- Features: eBay arbitrage, Muncheye scanning, GPU compatibility DB, pallet sourcing, scam detection
- 71 docs including daily logs, API specs, agent briefs, pricing references
- Team: Manager, Coder, QA, Marketing Researcher, AI Inference Specialist, Gaming Build Specialist, PC Build Specialist

## Query to Check for Ideas

```python
import sqlite3, json, os
conn = sqlite3.connect('/home/successbrian/anything-llm/server/storage/anythingllm.db')
base = '/home/successbrian/anything-llm/storage/documents/custom-documents'

# Get doc filenames per workspace
for ws_id, ws_name in [(8,'Agent Ecosystem'),(7,'DealsDesk'),(2,'ContactFlowCRM'),(1,'CryptoStreemz')]:
    docs = conn.execute('SELECT filename FROM workspace_documents WHERE workspaceId=?',(ws_id,)).fetchall()
    print(f'{ws_name}: {len(docs)} docs')
    
# Search for specific terms
for kw in ['saas','product','business','idea','startup']:
    count = conn.execute("SELECT COUNT(*) FROM workspace_documents WHERE filename LIKE ?", (f'%{kw}%',)).fetchone()[0]
    print(f'{kw}: {count} matches')
```
