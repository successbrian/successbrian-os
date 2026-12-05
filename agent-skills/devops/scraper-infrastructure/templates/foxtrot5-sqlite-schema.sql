-- SQLite schema for foxtrot5 mantis node
-- Tracks tasks alongside person records for sync reconciliation

CREATE TABLE IF NOT EXISTS workload_msv (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id INTEGER,                    -- references people.tasks.id (msv_enrich)
    source_id INTEGER NOT NULL,         -- references people.people.id  
    full_name TEXT NOT NULL,
    state TEXT,
    city TEXT, 
    phone TEXT,
    status TEXT DEFAULT 'pending',        -- pending, done, error, synced
    synced INTEGER DEFAULT 0,
    locked_at TIMESTAMP,
    done_at TIMESTAMP,
    result_json TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_msv_status ON workload_msv(status);
CREATE INDEX IF NOT EXISTS idx_msv_synced ON workload_msv(synced);
CREATE INDEX IF NOT EXISTS idx_msv_task_id ON workload_msv(task_id);

-- For maigret/social scans
CREATE TABLE IF NOT EXISTS workload_social (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    platform TEXT,
    status TEXT DEFAULT 'pending',
    result_json TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- For holehe email checks  
CREATE TABLE IF NOT EXISTS workload_holehe (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT,
    task_id INTEGER,
    status TEXT DEFAULT 'pending',
    result_json TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);