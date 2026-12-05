#!/usr/bin/env python3
"""
safe_clean.py — extremely safe cleaning.

NEVER deletes. Only moves items to a timestamped quarantine directory.
Defaults to DRY RUN (reports what it WOULD do, changes nothing).
Use --apply to actually quarantine. Use --restore to undo.

Exit codes: 0 = clean, 1 = blocked (references/missing), 2 = usage.

Examples:
  safe_clean.py /path/junk.md /path/stale-skill/            # dry run
  safe_clean.py --apply /path/junk.md                       # quarantine
  safe_clean.py --restore ~/.hermes/skill-trash/manifest-<ts>.json
"""

import argparse
import json
import os
import shutil
import sys
import time
from datetime import datetime, timezone

QUARANTINE_ROOT = os.path.expanduser("~/.hermes/skill-trash")
PROFILES = os.path.expanduser("~/.hermes/profiles")


def ts():
    return datetime.now().strftime("%Y%m%d-%H%M%S")


def reference_hits(path):
    """Return files under ~/.hermes/profiles whose content mentions the name."""
    base = os.path.basename(path.rstrip("/"))
    if not base:
        return []
    # Always check the full basename; also check the stem (name without
    # extension) when it is long enough to be distinctive — avoids matching
    # common short words like "dry"/"run"/"log" everywhere.
    names = {base}
    stem = os.path.splitext(base)[0]
    if len(stem) >= 5:
        names.add(stem)
    hits = []
    if not os.path.isdir(PROFILES):
        return hits
    for root, dirs, files in os.walk(PROFILES):
        depth = root[len(PROFILES):].count(os.sep)
        if depth > 4:
            dirs[:] = []
            continue
        if ".git" in dirs:
            dirs.remove(".git")
        for f in files:
            if f.endswith((".json", ".md", ".py", ".yaml", ".yml", ".sh",
                           ".service", ".timer", ".conf", ".toml")):
                fp = os.path.join(root, f)
                try:
                    with open(fp, "r", errors="ignore") as fh:
                        text = fh.read(8192)
                    if any(n in text for n in names):
                        hits.append(fp)
                except Exception:
                    pass
    return hits


def read_preview(path):
    """Short preview for the READ gate."""
    if os.path.isdir(path):
        try:
            entries = sorted(os.listdir(path))[:10]
            return "DIR (%d entries): %s" % (len(os.listdir(path)),
                                             ", ".join(entries))
        except Exception as e:
            return "DIR (unreadable: %s)" % e
    try:
        with open(path, "r", errors="ignore") as f:
            head = "".join(f.readlines()[:5]).strip()
        sz = os.path.getsize(path)
        return "FILE (%d bytes) head: %s" % (sz, head[:300])
    except Exception as e:
        return "FILE (unreadable: %s)" % e


def quarantine(path, root, entries):
    base = os.path.basename(path.rstrip("/")) or "item"
    os.makedirs(root, exist_ok=True)
    dest_dir = os.path.join(root, "%s.%s" % (base, ts()))
    if os.path.exists(dest_dir):
        dest_dir = "%s-%d" % (dest_dir, int(time.time()) % 1000)
    shutil.move(path, dest_dir)
    entries.append({
        "original": os.path.abspath(path),
        "quarantined_to": os.path.abspath(dest_dir),
        "time": datetime.now(timezone.utc).isoformat(),
    })
    return dest_dir


def restore(manifest_path):
    if not os.path.exists(manifest_path):
        print("Manifest not found: %s" % manifest_path)
        return 2
    with open(manifest_path) as f:
        entries = json.load(f)
    for e in entries:
        src = e["quarantined_to"]
        dst = e["original"]
        if not os.path.exists(src):
            print("[SKIP] %s missing" % src)
            continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if os.path.exists(dst):
            print("[SKIP] target exists: %s" % dst)
            continue
        shutil.move(src, dst)
        print("[RESTORED] %s" % dst)
    return 0


def main():
    p = argparse.ArgumentParser(
        description="Extremely safe cleaning (quarantine-only, dry-run default).")
    p.add_argument("paths", nargs="*", help="Files/dirs to clean.")
    p.add_argument("--apply", action="store_true",
                   help="Actually quarantine (default is dry run).")
    p.add_argument("--quarantine", default=QUARANTINE_ROOT,
                   help="Quarantine root dir (default ~/.hermes/skill-trash).")
    p.add_argument("--restore", metavar="MANIFEST", help="Restore from manifest (undo).")
    p.add_argument("--no-refcheck", action="store_true", help="Skip reference check.")
    args = p.parse_args()

    if args.restore:
        return restore(args.restore)

    if not args.paths:
        p.print_help()
        return 2

    root = os.path.expanduser(args.quarantine)
    mode = "APPLY (quarantine)" if args.apply else "DRY RUN (no changes)"
    print("== safe_clean.py [%s] ==" % mode)
    entries = []
    blocked = []

    for path in args.paths:
        path = os.path.abspath(os.path.expanduser(path))
        print("\n--- %s" % path)
        if not os.path.exists(path):
            print("  [SKIP] does not exist")
            blocked.append(path)
            continue
        print("  READ: %s" % read_preview(path))
        if not args.no_refcheck:
            refs = reference_hits(path)
            if refs:
                print("  [BLOCK] referenced by %d file(s):" % len(refs))
                for r in refs[:10]:
                    print("      - %s" % r)
                blocked.append(path)
                continue
            print("  REFS: none found")
        if args.apply:
            dest = quarantine(path, root, entries)
            print("  [QUARANTINED] -> %s" % dest)
        else:
            print("  [WOULD QUARANTINE] -> %s/<%s.%s/>"
                  % (root, os.path.basename(path), ts()))

    if args.apply and entries:
        manifest_path = os.path.join(root, "manifest-%s.json" % ts())
        with open(manifest_path, "w") as f:
            json.dump(entries, f, indent=2)
        print("\nManifest written: %s" % manifest_path)
        print("Restore with: safe_clean.py --restore %s" % manifest_path)

    if blocked:
        print("\n%d item(s) BLOCKED (missing or referenced). Nothing removed for those."
              % len(blocked))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
