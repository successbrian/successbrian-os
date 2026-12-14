#!/usr/bin/env python3
"""B22: alpha-side disk guard for node-zero VPS (srv1485029).
Read-only: ssh df from alpha, no writes to the box. Fails loud at
>=95% so a refilling disk is caught before it takes follow-api
/sync down again (2026-11-13..15 outage; disk 100% again
2026-12-14). Cleanup/containment on the box stays Brian-gated."""
import re, subprocess, sys
THRESHOLD = 95
def parse_pct(df_out):
    m = re.search(r"(\d+)%\s+/\s*$", df_out.strip(), re.M)
    return int(m.group(1)) if m else None
def main():
    if "--selftest" in sys.argv:
        assert parse_pct("/dev/sda1 193G 193G 32M 100% /") == 100
        assert parse_pct("/dev/sda1 193G 100G 93G 52% /") == 52
        assert parse_pct("garbage") is None
        print("VPS_DISK_GUARD_SELFTEST_OK"); return 0
    r = subprocess.run(["ssh","-o","ConnectTimeout=15","-o","BatchMode=yes",
                        "root@100.118.196.66","df -h / | tail -1"],
                       capture_output=True, text=True, timeout=40)
    pct = parse_pct(r.stdout)
    if pct is None:
        print(f"VPS_DISK_UNREADABLE rc={r.returncode} out={r.stdout.strip()[:120]} err={r.stderr.strip()[:120]}")
        return 1
    if pct >= THRESHOLD:
        print(f"VPS_DISK_FULL pct={pct} threshold={THRESHOLD} df={r.stdout.strip()}")
        return 1
    print(f"VPS_DISK_OK pct={pct}")
    return 0
if __name__ == "__main__":
    sys.exit(main())
