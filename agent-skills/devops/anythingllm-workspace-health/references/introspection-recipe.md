# AnythingLLM Introspection Recipe

Copy-paste commands for auditing AnythingLLM workspaces on K11. All metadata is in the **SQLite** database at `/home/successbrian/anything-llm/server/storage/anythingllm.db`. Document bodies are on-disk JSON.

> ⚠️ **200+ char limit workaround:** SQLite queries are easier to run via a Python one-liner than sqlite3 CLI (which needs careful shell escaping for the quoted column names). Use the provided Python commands.

## Live workspace vs Postgres shadow
The running AnythingLLM server uses **SQLite**. There is a PostgreSQL `anythingllm` database too, but it is a stale legacy shadow with DIFFERENT workspace IDs. The live SQLite workspaces:

| id | Name | Slug |
|----|------|------|
| 1 | CryptoStreemz | cryptostreemz |
| 2 | ContactFlowCRM | contactflowcrm |
| 3 | Real Estate | real-estate |
| 4 | People Pipeline | people-pipeline |
| 5 | GotBackup | gotbackup |
| 6 | Content & SEO | content-seo |
| **7** | **DealsDesk** | **dealsdesk** |
| 8 | Agent Ecosystem | agent-ecosystem |
| 9 | Hardware Fleet | hardware-fleet |
| 10 | Personal Finance | personal-finance |

Note: workspace 7 = DealsDesk in SQLite. The old Postgres had id 46 = Deal Desk. They are NOT the same workspace ID.

## List all workspaces
```bash
python3 -c "import sqlite3; c=sqlite3.connect('/home/successbrian/anything-llm/server/storage/anythingllm.db'); [print(f'{r[0]}: {r[1]} ({r[2]})') for r in c.execute('SELECT id, name, slug FROM workspaces ORDER BY id')]"
```

## List documents in a workspace (replace 7 with the workspace id)
```bash
python3 -c "
import sqlite3
c=sqlite3.connect('/home/successbrian/anything-llm/server/storage/anythingllm.db')
for r in c.execute('SELECT filename, docpath, createdAt FROM workspace_documents WHERE workspaceId = 7 ORDER BY createdAt DESC'):
    print(f'{r[0]}\n  path: {r[1]}\n  created: {r[2]}\n')
"

## Read a single document body
```bash
python3 -c "import json; d=json.load(open('/home/successbrian/anything-llm/storage/documents/custom-documents/<filename>.json')); print(d.get('pageContent','')[:3000])"
```
If the docpath starts with `direct-uploads/`, the JSON is at `/home/successbrian/anything-llm/storage/documents/direct-uploads/<filename>.json`.

## Read ALL docs in a workspace (loop)
```bash
python3 -c "
import sqlite3, json, os
c=sqlite3.connect('/home/successbrian/anything-llm/server/storage/anythingllm.db')
STORAGE = '/home/successbrian/anything-llm/storage/documents'
for fn, dp, _ in c.execute('SELECT filename, docpath, createdAt FROM workspace_documents WHERE workspaceId = 7 ORDER BY createdAt DESC'):
    fpath = os.path.join(STORAGE, dp) if not dp.startswith('/') else dp
    try:
        d = json.load(open(fpath))
        print(f'===== {fn} =====')
        print(d.get('pageContent','')[:1200])
    except: print(f'[could not read {fpath}]')
"

## Freshness check across every workspace (SQLite)
```bash
python3 -c "
import sqlite3
c=sqlite3.connect('/home/successbrian/anything-llm/server/storage/anythingllm.db')
for r in c.execute('SELECT w.name, COUNT(wd.id), MIN(wd.createdAt), MAX(wd.createdAt) FROM workspaces w LEFT JOIN workspace_documents wd ON w.id = wd.workspaceId GROUP BY w.id ORDER BY MAX(wd.createdAt) IS NULL, w.id'):
    print(f'{r[0]:20s} | {r[1]:3d} docs | {str(r[2] or \"-\" )[:22]:22s} | {str(r[3] or \"-\")[:22]:22s}')
"

## API keys (from SQLite — these DO work)
```bash
python3 -c "
import sqlite3
c=sqlite3.connect('/home/successbrian/anything-llm/server/storage/anythingllm.db')
for r in c.execute('SELECT id, secret FROM api_keys'):
    print(f'{r[0]}: {r[1]}')
"

## Cross-check cited numbers against the live source DB
Example — workspace doc claimed "18K listings, none evaluated":
```bash
sudo -u postgres psql -d ecosystem_central -c "SELECT COUNT(*) AS total, COUNT(deal_tier) FILTER (WHERE deal_tier IS NOT NULL) AS evaluated FROM marketplace_listings;"
```

## Cross-workspace content search (find if a topic exists anywhere)

When asked "did I put [topic] in AnythingLLM?" — do a global filename search across all workspaces:

```bash
python3 -c "
import sqlite3
c=sqlite3.connect('/home/successbrian/anything-llm/server/storage/anythingllm.db')
keyword = 'teams'  # change this
for r in c.execute('SELECT w.name, wd.filename, wd.createdAt FROM workspaces w JOIN workspace_documents wd ON w.id = wd.workspaceId WHERE LOWER(wd.filename) LIKE ? ORDER BY wd.createdAt DESC', ('%' + keyword + '%',)):
    print(f'[{r[0]}] {r[1][:60]} | {r[2]}')
"
```

Replace `keyword` value with your search term. The JOIN gives you workspace name + filename + creation date in one query.

**Pattern:** If you get zero results and the user expected the content to be there, say "Not found in any workspace" — don't keep searching. The answer is definitive.

## Gotchas (verified the hard way)
- **SQLite is live, Postgres is legacy.** ALWAYS confirm which database you connected to before reporting any workspace ID or doc count. Querying Postgres and reporting those numbers as live truth will give the user wrong answers and erode trust. The two DBs have different workspace IDs (SQLite id 7=DealsDesk, PG id 46=Deal Desk), different doc totals, and different doc content. If in doubt, the Python sqlite3 commands above are definitive.
- Columns are quoted camelCase: `"workspaceId"`, `"docId"`, `"createdAt"`.
- Storage path has NO `server/` segment: `/home/successbrian/anything-llm/storage/documents/custom-documents/`.
- HTTP API auth (/api/v1/workspaces with Bearer / X-AnythingLLM-API-Key / query param) returned "No valid api key found" for all variants. Use Postgres.
- No `documents` table in Postgres; metadata is in `workspace_documents`, bodies are on-disk JSON.
- Docker AnythingLLM is not the live instance; `anythingllm-server.service` (systemd, node/yarn) is.

## Does the daily sweep feed a workspace?
Grep the sweep skill for the workspace slug/id:
```bash
grep -rl "deal-desk\|<workspace-slug>\|<id>" /home/successbrian/.hermes/skills/deal-desk/ 2>/dev/null
```
If nothing matches, the workspace is static (not refreshed by the sweep).

## Orphan detection — files on disk vs registered in DB

When you suspect data was written to AnythingLLM storage but isn't showing up in any workspace, check for orphans:

```bash
python3 -c "
import sqlite3, os, json
STORAGE = '/home/successbrian/anything-llm/storage/documents/custom-documents'
ALTDIR = '/home/successbrian/anything-llm/storage/documents/direct-uploads'

# Count files on disk in both dirs
disk_files = 0
for d in [STORAGE, ALTDIR]:
    if os.path.isdir(d):
        disk_files += len([f for f in os.listdir(d) if f.endswith('.json') and os.path.isfile(os.path.join(d, f))])
print(f'Files on disk: {disk_files}')

# Count registered docs
c = sqlite3.connect('/home/successbrian/anything-llm/server/storage/anythingllm.db')
registered = c.execute('SELECT COUNT(*) FROM workspace_documents').fetchone()[0]
print(f'Registered in DB: {registered}')
print(f'Gap (orphans): {disk_files - registered}')

# Show the 10 most-recently-created files on disk that are NOT registered
registered_fnames = set(r[0] for r in c.execute('SELECT filename FROM workspace_documents'))
print('\\n=== TOP 10 RECENT ORPHANS (newest first) ===')
all_files = []
for d in [STORAGE, ALTDIR]:
    if os.path.isdir(d):
        all_files.extend(os.path.join(d, f) for f in os.listdir(d) if f.endswith('.json'))
all_files.sort(key=os.path.getctime, reverse=True)
count = 0
for fpath in all_files:
    fname = os.path.basename(fpath)
    if fname not in registered_fnames:
        fsize = os.path.getsize(fpath)
        fctime = os.path.getctime(fpath)
        import datetime
        print(f'  {datetime.datetime.fromtimestamp(fctime).strftime(\"%Y-%m-%d %H:%M\")} {fsize:>7}B {fname[:70]}')
        count += 1
        if count >= 10: break
"

If the gap is large, the most useful orphans are the ones created most recently (likely from the current session's work). The above `ls -t` trick surfaces them in order.

## Rescue orphans by re-uploading

Orphan JSON files can't be registered retroactively — they need to be re-uploaded through the AnythingLLM UI or document-ingestion pipeline. To check an orphan's content before deciding to re-upload:

```bash
python3 -c "import json; d=json.load(open('/home/successbrian/anything-llm/storage/documents/custom-documents/<orphan-filename>.json')); print(d.get('pageContent','')[:500])"
```
