#!/usr/bin/env node
/**
 * Compact a bloated LanceDB table (append-only version accumulation).
 * For lancedb 0.15.0 — the old cleanup_old_versions()/compact_files() are GONE;
 * use table.optimize({ cleanupOlderThan }) instead.
 *
 * cleanupOlderThan: new Date() removes ALL old versions except the current one.
 *
 * Usage:
 *   cd /home/successbrian/anything-llm/server
 *   node compact_lancedb.js <tableName> [dbDir]
 *
 * Defaults: tableName=dealsdesk, dbDir=/home/successbrian/anything-llm/storage/lancedb
 *
 * Runs ~27 min at 100% CPU for 94K rows / 11K versions. It rewrites data/ FIRST,
 * then prunes old manifests at the END — disk does not shrink until the very end.
 * Run it as a background process (notify_on_complete=true), do not abort early.
 */
const { connect } = require("@lancedb/lancedb");

const TABLE = process.argv[2] || "dealsdesk";
const DB_DIR = process.argv[3] || "/home/successbrian/anything-llm/storage/lancedb";

async function main() {
  console.log(`Connecting to ${DB_DIR} ...`);
  const db = await connect(DB_DIR);

  const tables = await db.tableNames();
  console.log(`Tables: ${tables.join(", ")}`);
  if (!tables.includes(TABLE)) {
    console.error(`ERROR: table ${TABLE} not found`);
    process.exit(1);
  }

  const tbl = await db.openTable(TABLE);
  const before = await tbl.countRows();
  console.log(`Rows before optimize: ${before}`);

  console.log(`Running optimize(cleanupOlderThan=now) — pruning all old versions...`);
  const t0 = Date.now();
  const stats = await tbl.optimize({ cleanupOlderThan: new Date() });
  const elapsed = ((Date.now() - t0) / 1000).toFixed(1);
  console.log(`optimize() complete in ${elapsed}s`);
  console.log(`OptimizeStats: ${JSON.stringify(stats)}`);

  const after = await tbl.countRows();
  console.log(`Rows after optimize: ${after}`);
  if (after !== before) {
    console.error(`WARNING: row count changed ${before} -> ${after}`);
    process.exit(2);
  }
  console.log("Row count unchanged — data intact.");
}

main().catch((e) => {
  console.error("FATAL:", e);
  process.exit(1);
});
