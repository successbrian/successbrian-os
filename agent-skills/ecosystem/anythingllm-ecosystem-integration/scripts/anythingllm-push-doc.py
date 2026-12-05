#!/usr/bin/env python3
"""
AnythingLLM Push Document Script — Direct SQLite write, no API key needed.

Usage:
    python3 anythingllm-push-doc.py <doc_json_path> <workspace_slug>

Example:
    python3 anythingllm-push-doc.py /tmp/rural-freeze-prep-doc.json rural-freeze-prep

DB:     /home/successbrian/anything-llm/storage/anythingllm.db
Storage: /home/successbrian/anything-llm/storage/documents/custom-documents/

Doc JSON format:
{
  "id": "unique-doc-id-v1",
  "title": "Document Title",
  "docAuthor": "Agent Name",
  "description": "Brief description",
  "docSource": "source",
  "chunkSource": "category",
  "published": true,
  "wordCount": 500,
  "pageContent": "Full text..."
}
"""
import sqlite3, json, shutil, sys

DB = '/home/successbrian/anything-llm/storage/anythingllm.db'
STORAGE = '/home/successbrian/anything-llm/storage/documents/custom-documents/'

def push_doc(doc_path: str, slug: str) -> None:
    with open(doc_path) as f:
        doc = json.load(f)

    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute("SELECT id FROM workspaces WHERE slug = ?", (slug,))
    row = cur.fetchone()
    if not row:
        print(f"ERROR: Workspace '{slug}' not found. Available:")
        cur.execute("SELECT slug FROM workspaces ORDER BY slug")
        for (s,) in cur.fetchall():
            print(f"  - {s}")
        conn.close()
        return

    ws_id = row[0]
    print(f"Workspace '{slug}' ID: {ws_id}")

    cur.execute("SELECT id FROM workspace_documents WHERE docId = ?", (doc['id'],))
    if cur.fetchone():
        print(f"Document '{doc['id']}' already exists — skipping insert.")
    else:
        cur.execute("""
            INSERT INTO workspace_documents
            (docId, filename, docpath, workspaceId, metadata, pinned, watched)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            doc['id'],
            f"{doc['id']}.json",
            f"/storage/documents/custom-documents/{doc['id']}.json",
            ws_id,
            json.dumps({'title': doc.get('title', doc['id'])}),
            0, 0
        ))
        conn.commit()
        print(f"Inserted '{doc['id']}' into workspace '{slug}'")

    conn.close()
    shutil.copy(doc_path, f"{STORAGE}{doc['id']}.json")
    print(f"File copied to: {STORAGE}{doc['id']}.json")


if __name__ == '__main__':
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    push_doc(sys.argv[1], sys.argv[2])
