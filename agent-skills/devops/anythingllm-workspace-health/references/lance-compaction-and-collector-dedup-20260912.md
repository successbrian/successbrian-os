# LanceDB compaction + collector dedup guard (2026-09-12)

The two "critical" AnythingLLM cleanup items, executed and verified end-to-end.

## 1. Collector re-ingestion loop — killed + dedup guard deployed

**Root cause:** DealsDesk's marketplace monitor re-POSTs the same raw text
(`raw-vendor-contact-unknown`, `raw-inventory-lot-mixed-lot`, plus ~90 other
`raw-vendor-contact-*` vendor-page scrapes) to the collector's `/process-raw-text`
endpoint every cycle. `collector/processRawText/index.js` wrote a fresh-UUID file
each time with **no dedup** — so `workspace_documents` (W7) hit 83,237 rows where
~83,092 were pure duplicates of 31 distinct logical raw-* docs.

**The collector is a systemd service, NOT a bare process.** Kill it the right way:
```
systemctl is-enabled anythingllm-collector.service   # was enabled
sudo -n systemctl stop anythingllm-collector.service  # Restart=on-failure, stop holds
sudo -n systemctl disable anythingllm-collector.service
```
Note `Restart=on-failure` + `ExecStart=/usr/local/bin/yarn start` (not `node index.js`
directly). After stop the unit shows `failed`/`disabled`; verify the process is gone:
`ps aux | grep 'collector.*index.js' | grep -v grep` → empty.

**Dedup guard (deployed in `collector/processRawText/index.js`):** filesystem-prefix
check, simpler than the SHA-256 sidecar design in `references/collector-dedup-guard.md`:
```js
function rawTextAlreadyStored(logicalSlug) {
  const dir = path.join(documentsFolder, "custom-documents");
  if (!fs.existsSync(dir)) return false;
  const prefix = `raw-${logicalSlug}-`;
  for (const f of fs.readdirSync(dir)) {
    if (f.startsWith(prefix) && f.endsWith(".json")) return true;
  }
  return false;   // fail open on read error
}
// in processRawText(): skip write if rawTextAlreadyStored(stripAndSlug(metadata.title))
```
Verify with `STORAGE_DIR=/home/successbrian/anything-llm/storage NODE_ENV=production`
when loading the module bare (production branch reads `process.env.STORAGE_DIR` — the
module-load test fails without it; that's a test-env artifact, not a code bug).

## 2. SQLite duplicate purge

Dedupe `workspace_documents` (W7) to one copy per logical name. The 42-char
`-<UUID>.json` suffix is stripped to derive the logical name; short filenames
(< 42 chars, e.g. `995-box-market-strategy.md`) are already unique and must NOT be
collapsed — use a CASE so they keep their own key:
```sql
-- keep MIN(id) per logical key, delete the rest
DELETE FROM workspace_documents WHERE workspaceId=7 AND id NOT IN (
  SELECT MIN(id) FROM workspace_documents WHERE workspaceId=7
  GROUP BY CASE WHEN length(filename) >= 42
                THEN substr(filename,1,length(filename)-42)
                ELSE filename END
);
VACUUM;   -- 129 MB -> 75 MB
```
Result: 83,237 -> 148 rows in W7; total `workspace_documents` across all workspaces
fell to 775. **Back up first:** `cp -a anythingllm.db anythingllm.db.bak-YYYYMMDD-pre-purge`.
The SQLite row purge does NOT shrink the LanceDB vector store — that's a separate op.

## 3. LanceDB compaction — lancedb 0.15.0 API is `optimize()`

The skill's old guidance (`cleanup_old_versions` + `compact_files`) is **wrong for
0.15.0**. The correct API is `table.optimize({ cleanupOlderThan: Date })`. Find the
version: `cat anything-llm/server/node_modules/@lancedb/lancedb/package.json | grep version`.
Check the method exists before writing code: `grep -n "optimize\|cleanupOlderThan"
node_modules/@lancedb/lancedb/dist/table.d.ts`.

Run from the server dir so `@lancedb/lancedb` resolves (the collector has NO copy of it):
```
cd /home/successbrian/anything-llm/server && node compact_lancedb.js dealsdesk
```
Observed on dealsdesk (94,459 rows, 11,269 stale manifests, 70 GB `_versions/`):
- `prune.bytesRemoved: 73,782,112,549` (~73.8 GB), `oldVersionsRemoved: 11269`
- `dealsdesk.lance` 70 GB -> 226 MB; row count unchanged
- **~27 min wall clock at ~100% CPU.** It rewrites `data/` first (grew 678M->882M
  mid-run), then prunes `_versions/` at the END. Disk free does NOT move until the
  very end — run as a background process and poll, don't abort at 10-20 min thinking
  it's hung. Foreground `terminal()` caps at 600s and will kill it.

## Remaining follow-ups (queued in SBOS under goal 22)
- Add a recurring LanceDB compaction/retention cron (weekly, low-load window).
- Delete empty-shell workspaces (Oliabo Monolith, Financial, AI Agency, Crypto Research).
- Re-home 4 orphaned `.lance` tables (successbrian-ecosystem 21MB, k11-alpha-workspace,
  successbrian-skills, deal-desk).
- Stale Postgres shadow DB disposition (needs Brian sign-off — destructive).
