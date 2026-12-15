#!/usr/bin/env python3
"""Intel combing status / QA probe. Prints one line per fact;
--check-archive verifies the Mavity archive hash file exists and
the tar listing count matches the manifest count."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from intel_comb_common import connect  # noqa: E402

ARCHIVE = os.path.expanduser("~/backups/2026-12-14-mavity-openclaw-transcripts")


def main():
    if "--check-archive" in sys.argv:
        ok = True
        for name in ("sessions.tar.zst", "sessions.tar.zst.sha256",
                     "manifest-sizes.txt", "tar-listing.txt"):
            p = os.path.join(ARCHIVE, name)
            print(name, os.path.getsize(p) if os.path.exists(p) else "MISSING")
            ok = ok and os.path.exists(p) and os.path.getsize(p) > 0
        if ok:
            man = sum(1 for _ in open(os.path.join(ARCHIVE, "manifest-sizes.txt")))
            lst = sum(1 for _ in open(os.path.join(ARCHIVE, "tar-listing.txt")))
            print(f"manifest_files={man} tar_entries={lst}")
            # tar listing includes directory entries; files must be >= manifest
            ok = lst >= man
        print("ARCHIVE_OK" if ok else "ARCHIVE_BAD")
        sys.exit(0 if ok else 1)
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT source, status, count(*) FROM successbrian_os.intel_comb_chunks "
                "GROUP BY source, status ORDER BY 1,2")
    for r in cur.fetchall():
        print("chunks", r)
    cur.execute("SELECT judge_status, count(*) FROM successbrian_os.intel_comb_items "
                "GROUP BY judge_status ORDER BY 1")
    for r in cur.fetchall():
        print("items", r)
    cur.execute("SELECT count(*) FROM successbrian_os.intel_comb_items "
                "WHERE second_brain_id IS NOT NULL")
    print("landed", cur.fetchone()[0])
    cur.execute("SELECT canonical_name, name_key, allm_workspace, status "
                "FROM successbrian_os.intel_comb_entities ORDER BY id LIMIT 20")
    for r in cur.fetchall():
        print("entity", r)
    conn.close()


if __name__ == "__main__":
    main()
