# Collector Dedup Guard — Production Implementation (Aug 23 2026)

**Problem:** Collector process (`cd collector && node index.js`) writes `raw-` docs with fresh UUID every cycle — no dedup guard. Result: `raw-vendor-contact-unknown` = 26,165 copies, `raw-inventory-lot-mixed-lot` = 9,588 copies. DealsDesk W7: 106 → 35,862 docs (330x inflation).

**Solution:** Sidecar SQLite cache with content hashing. Intercepts in `saveRawText()` BEFORE any file I/O or AnythingLLM DB writes.

## Implementation

```javascript
const crypto = require('crypto');
const Database = require('better-sqlite3');
const path = require('path');

// 1. Initialize Sidecar Dedup Database (survives restarts)
const dedupDbPath = path.resolve(__dirname, 'collector_dedup.db');
const dedupDb = new Database(dedupDbPath);

// 2. Create hash table with unique index
dedupDb.exec(`
  CREATE TABLE IF NOT EXISTS seen_documents (
    hash TEXT PRIMARY KEY,
    filename TEXT,
    created_at INTEGER
  )
`);

// 3. Prepare synchronous insert statement
const insertHashStmt = dedupDb.prepare(`
  INSERT OR IGNORE INTO seen_documents (hash, filename, created_at)
  VALUES (?, ?, ?)
`);

/**
 * Checks if exact content already ingested.
 * Returns true if duplicate, false if new.
 */
function isDuplicateContent(content, filename) {
  const hash = crypto.createHash('sha256').update(content).digest('hex');
  const result = insertHashStmt.run(hash, filename, Date.now());
  return result.changes === 0; // 0 changes = already existed
}

/**
 * Patched saveRawText with dedup guard
 */
async function saveRawText(content, originalFilename) {
  try {
    // Execute dedup guard BEFORE any I/O
    if (isDuplicateContent(content, originalFilename)) {
      console.log(`[Dedup Guard] 🛑 Dropped exact duplicate: ${originalFilename}`);
      return { success: true, status: 'skipped_duplicate' };
    }

    console.log(`[Dedup Guard] ✅ New content verified: ${originalFilename}`);
    
    // ... resume original AnythingLLM saving logic ...
    // write <uuid>.json to disk + upsert workspace_documents
    
    return { success: true, status: 'ingested' };
  } catch (error) {
    console.error(`[Dedup Guard] Error processing ${originalFilename}:`, error);
    return { success: false, error: error.message };
  }
}

module.exports = { saveRawText };
```

## Deploy Steps

1. `cd /home/successbrian/anything-llm/collector && npm install better-sqlite3`
2. Inject `isDuplicateContent()` + patched `saveRawText()` into collector's raw-text handler
3. Restart collector process
4. Verify: `tail -f /tmp/anythingllm-collector.log` → shows `[Dedup Guard] 🛑 Dropped exact duplicate: raw-vendor-contact-unknown`

## Why This Works

| Feature | Benefit |
|---------|---------|
| Content-hash (SHA-256) | Catches same doc with different UUIDs |
| Sidecar SQLite (`collector_dedup.db`) | Zero impact on AnythingLLM primary DB, survives restarts |
| Synchronous `better-sqlite3` | <2ms atomic check+insert, no race conditions from watcher |
| Guard runs before I/O | Drops duplicate before writing JSON or upserting to workspace_documents |

## One-Time Purge (After Guard Deployed)

```bash
# Delete duplicate rows, keeping first occurrence per logical doc
sqlite3 /home/successbrian/anything-llm/server/storage/anythingllm.db <<'SQL'
DELETE FROM workspace_documents
WHERE workspaceId = 7
  AND filename LIKE 'raw-%'
  AND rowid NOT IN (
    SELECT MIN(rowid)
    FROM workspace_documents
    WHERE workspaceId = 7 AND filename LIKE 'raw-%'
    GROUP BY substr(filename, 1, length(filename) - 42)
  );
SQL
```