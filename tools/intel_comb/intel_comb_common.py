#!/usr/bin/env python3
"""Intel combing pipeline — common pieces.

Brian, 2026-12-14: "we should be combing through all of our intel
this way." Source #1: Mavity OpenClaw transcripts. The pipeline is
source-agnostic: every source produces chunks in one format
{chunk_id, source, source_id, date, provenance, text}; a small
local model (node-zero Qwen3 8B) extracts structured intel items;
items stay PROPOSALS until judged (Sonic gate) before landing in
altair.second_brain / AnythingLLM as fact.

State lives in Postgres (ecosystem_central):
  successbrian_os.intel_comb_chunks  one row per chunk, resumable
  successbrian_os.intel_comb_items   extracted items + judge state
"""
import hashlib
import os
import re
import sys

sys.path.insert(0, os.path.expanduser("~/successbrian-os/tools"))
import sbos_common  # noqa: E402

DDL = """
CREATE TABLE IF NOT EXISTS successbrian_os.intel_comb_chunks (
    chunk_id    TEXT PRIMARY KEY,
    source      TEXT NOT NULL,
    source_id   TEXT NOT NULL,
    chunk_date  DATE,
    provenance  TEXT,
    chars       INT NOT NULL,
    text        TEXT NOT NULL,
    status      TEXT NOT NULL DEFAULT 'pending',
    attempts    INT NOT NULL DEFAULT 0,
    last_error  TEXT,
    model       TEXT,
    extracted   JSONB,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS intel_comb_chunks_status_idx
    ON successbrian_os.intel_comb_chunks (source, status);
CREATE TABLE IF NOT EXISTS successbrian_os.intel_comb_items (
    id            BIGSERIAL PRIMARY KEY,
    chunk_id      TEXT NOT NULL REFERENCES successbrian_os.intel_comb_chunks(chunk_id),
    source        TEXT NOT NULL,
    kind          TEXT NOT NULL,
    item_text     TEXT NOT NULL,
    confidence    REAL,
    provenance    TEXT,
    judge_status  TEXT NOT NULL DEFAULT 'proposal',
    judge_note    TEXT,
    second_brain_id BIGINT,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS intel_comb_items_judge_idx
    ON successbrian_os.intel_comb_items (judge_status, kind);
-- Entity cards (Brian approved 2026-12-14 23:56 CST, dig SB 110778,
-- PM 21830/21831): lookup-first cards, aliases, fact-entity links,
-- per-entity AnythingLLM workspace routing with pointer on fact row.
CREATE TABLE IF NOT EXISTS successbrian_os.intel_comb_entities (
    id            BIGSERIAL PRIMARY KEY,
    canonical_name TEXT NOT NULL,
    name_key      TEXT NOT NULL UNIQUE,
    kind          TEXT,
    aliases       JSONB NOT NULL DEFAULT '[]',
    allm_workspace TEXT,
    allm_doc      TEXT,
    status        TEXT NOT NULL DEFAULT 'proposal',
    summary       TEXT,
    summary_dirty BOOLEAN NOT NULL DEFAULT TRUE,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS successbrian_os.intel_comb_fact_entities (
    item_id    BIGINT NOT NULL REFERENCES successbrian_os.intel_comb_items(id),
    entity_id  BIGINT NOT NULL REFERENCES successbrian_os.intel_comb_entities(id),
    PRIMARY KEY (item_id, entity_id)
);
ALTER TABLE successbrian_os.intel_comb_items
    ADD COLUMN IF NOT EXISTS entities JSONB,
    ADD COLUMN IF NOT EXISTS span_start INT,
    ADD COLUMN IF NOT EXISTS span_end INT,
    ADD COLUMN IF NOT EXISTS span_quote TEXT,
    ADD COLUMN IF NOT EXISTS observed_date DATE,
    ADD COLUMN IF NOT EXISTS dedupe_hash TEXT,
    ADD COLUMN IF NOT EXISTS allm_workspace TEXT,
    ADD COLUMN IF NOT EXISTS allm_pointer TEXT;
CREATE INDEX IF NOT EXISTS intel_comb_items_dedupe_idx
    ON successbrian_os.intel_comb_items (dedupe_hash);
"""


def name_key(name):
    """Normalized lookup key: lowercase alnum only."""
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def workspace_slug(name):
    slug = re.sub(r"[^a-z0-9]+", "-", str(name).lower()).strip("-")
    return slug or None


def lookup_or_propose_entity(cur, name, kind=None, aliases=None):
    """Lookup-first: exact name_key or alias match returns the card;
    otherwise create a status='proposal' card (never silently canon)."""
    key = name_key(name)
    if not key:
        return None
    cur.execute("SELECT id, canonical_name, allm_workspace FROM "
                "successbrian_os.intel_comb_entities WHERE name_key=%s", (key,))
    row = cur.fetchone()
    if row:
        return row
    cur.execute("SELECT id, canonical_name, allm_workspace FROM "
                "successbrian_os.intel_comb_entities WHERE aliases @> %s::jsonb",
                (json_dumps([name]),))
    row = cur.fetchone()
    if row:
        return row
    cur.execute(
        "INSERT INTO successbrian_os.intel_comb_entities "
        "(canonical_name, name_key, kind, aliases, allm_workspace, status) "
        "VALUES (%s,%s,%s,%s::jsonb,%s,'proposal') "
        "ON CONFLICT (name_key) DO UPDATE SET updated_at=now() "
        "RETURNING id, canonical_name, allm_workspace",
        (name, key, kind, json_dumps(aliases or []), workspace_slug(name)))
    return cur.fetchone()


def json_dumps(obj):
    import json as _json
    return _json.dumps(obj)

# Credential-looking values never enter chunks, extraction output,
# second_brain, or AnythingLLM. Existence may be noted; values not.
REDACTIONS = [
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", re.S), "[REDACTED-PRIVATE-KEY]"),
    (re.compile(r"\bsk-[A-Za-z0-9_\-]{16,}\b"), "[REDACTED-KEY]"),
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"), "[REDACTED-KEY]"),
    (re.compile(r"\bAKIA[A-Z0-9]{16}\b"), "[REDACTED-KEY]"),
    (re.compile(r"\bxox[baprs]-[A-Za-z0-9\-]{10,}\b"), "[REDACTED-KEY]"),
    (re.compile(r"(?i)\b(bearer)\s+[A-Za-z0-9_\-\.]{16,}"), r"\1 [REDACTED]"),
    (re.compile(r"(?i)\b(password|passwd|api[_-]?key|secret|token|auth)\s*[:=]\s*\S+"), r"\1=[REDACTED]"),
]


def redact(text):
    n = 0
    for pat, repl in REDACTIONS:
        text, k = pat.subn(repl, text)
        n += k
    return text, n


def chunk_id(source, source_id, seq, text):
    h = hashlib.sha256(text.encode("utf-8", "ignore")).hexdigest()[:12]
    return f"{source}:{source_id}:{seq}:{h}"


def connect():
    return sbos_common.connect()


def init_tables(conn):
    with conn.cursor() as cur:
        cur.execute(DDL)
    conn.commit()
