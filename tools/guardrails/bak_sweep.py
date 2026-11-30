#!/usr/bin/env python3
"""bak_sweep.py — hourly safety net for QA check 79 (tree-stays-tidy).

Why (B34, 2026-11-30): the B23 pre-commit hook only fires at commit
time. An edit that leaves a *.bak* backup in the tree — especially an
edit to an untracked file, or a session that never commits — fails
check 79 until someone notices. That is the 2026-11-29 transient:
tools/ecosystem_intel/voice_tracker.py.bak-20261128 sat in the tree
Nov 28 19:40 -> Nov 29 08:10 with no commit in between, so the hook
never fired and check 79 failed its 08:02 run. The same bypass
recurred 2026-11-30 09:16 (two .bak files from the AppLab edit
session, still uncommitted at sweep time).

What it does: scans the successbrian-os tree with check 79's exact
pattern (find . -path ./.git -prune -o -type f -name '*.bak*' -print),
MOVES each stray backup — never deletes — to
~/backups/sbos-bak-cleanup-YYYY-MM-DD/ with a MANIFEST.txt naming the
original path, and skips files modified within GRACE_MIN (default 60)
so an in-progress edit session is never raced.

Modes:
  --dry-run   list what would move, move nothing
  --sweep     move stray backups (the cron mode)
  --selftest  temp-dir probes, no repo writes
"""
import argparse
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone

REPO = "/home/successbrian/successbrian-os"
BACKUP_ROOT = "/home/successbrian/backups"
GRACE_MIN = 60


def find_bak_files(root):
    """Check 79's exact pattern, as a list of paths relative to root."""
    out = subprocess.run(
        ["find", ".", "-path", "./.git", "-prune", "-o",
         "-type", "f", "-name", "*.bak*", "-print"],
        cwd=root, capture_output=True, text=True, check=True)
    return sorted(p for p in out.stdout.splitlines() if p)


def is_fresh(path, grace_min, now):
    return (now - os.path.getmtime(path)) < grace_min * 60


def sweep(root, backup_root, grace_min=GRACE_MIN, dry_run=False):
    """Move stray *.bak* files out of the tree. Returns (moved, skipped)."""
    now = time.time()
    today = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d")
    dest_dir = os.path.join(backup_root, f"sbos-bak-cleanup-{today}")
    moved, skipped = [], []
    for rel in find_bak_files(root):
        full = os.path.join(root, rel[2:] if rel.startswith("./") else rel)
        if is_fresh(full, grace_min, now):
            skipped.append(rel)
            continue
        if dry_run:
            moved.append(rel)
            continue
        os.makedirs(dest_dir, exist_ok=True)
        base = os.path.basename(rel)
        dest = os.path.join(dest_dir, base)
        n = 2
        while os.path.exists(dest):
            dest = os.path.join(dest_dir, f"{base}.{n}")
            n += 1
        shutil.move(full, dest)
        with open(os.path.join(dest_dir, "MANIFEST.txt"), "a") as fh:
            fh.write(f"{rel} -> {dest} "
                     f"{datetime.now(timezone.utc).astimezone().isoformat()}\n")
        moved.append(rel)
    return moved, skipped


def selftest():
    import tempfile
    tmp = tempfile.mkdtemp(prefix="bak-sweep-selftest-")
    try:
        root = os.path.join(tmp, "repo")
        broot = os.path.join(tmp, "backups")
        os.makedirs(os.path.join(root, "tools", "x"))
        os.makedirs(os.path.join(root, ".git"))
        old = os.path.join(root, "tools", "x", "a.py.bak-20261128")
        fresh = os.path.join(root, "tools", "x", "b.py.bak-20261130")
        normal = os.path.join(root, "tools", "x", "c.py")
        gitbak = os.path.join(root, ".git", "d.bak")
        for p in (old, fresh, normal, gitbak):
            with open(p, "w") as fh:
                fh.write("x")
        # Old file: mtime 2h ago -> must move. Fresh: now -> must stay.
        ancient = time.time() - 2 * 3600
        os.utime(old, (ancient, ancient))
        moved, skipped = sweep(root, broot, grace_min=60)
        assert moved == ["./tools/x/a.py.bak-20261128"], moved
        assert skipped == ["./tools/x/b.py.bak-20261130"], skipped
        assert not os.path.exists(old), "old .bak still in tree"
        assert os.path.exists(fresh), "fresh .bak was moved"
        assert os.path.exists(normal), "normal file touched"
        assert os.path.exists(gitbak), ".git file touched"
        dest = os.path.join(broot, datetime.now().strftime("%Y-%m-%d"),
                            "a.py.bak-20261128")
        # dest dir uses local date; find it regardless
        found = [os.path.join(dp, f) for dp, _, fs in os.walk(broot)
                 for f in fs if f == "a.py.bak-20261128"]
        assert found, "moved file not in backup root"
        manifest = os.path.join(os.path.dirname(found[0]), "MANIFEST.txt")
        assert os.path.exists(manifest), "no MANIFEST.txt"
        assert "a.py.bak-20261128" in open(manifest).read()
        # Dry run moves nothing.
        moved2, _ = sweep(root, broot, grace_min=0, dry_run=True)
        assert moved2 == ["./tools/x/b.py.bak-20261130"], moved2
        assert os.path.exists(fresh), "dry run moved a file"
        print("BAK_SWEEP_OK (selftest)")
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--sweep", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--root", default=REPO)
    ap.add_argument("--backup-root", default=BACKUP_ROOT)
    ap.add_argument("--grace-min", type=int, default=GRACE_MIN)
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    if not (args.dry_run or args.sweep):
        ap.error("one of --dry-run, --sweep, --selftest is required")
    moved, skipped = sweep(args.root, args.backup_root,
                           grace_min=args.grace_min,
                           dry_run=args.dry_run)
    print(f"{'would move' if args.dry_run else 'moved'}: {len(moved)}")
    for m in moved:
        print(f"  {m}")
    if skipped:
        print(f"skipped (fresh, within {args.grace_min}m grace): {len(skipped)}")
        for s in skipped:
            print(f"  {s}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
