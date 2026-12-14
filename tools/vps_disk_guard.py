#!/usr/bin/env python3
"""B22: alpha-side disk guard for node-zero VPS (srv1485029).
Read-only: ssh df from alpha, no writes to the box. Fails loud at
>=95% so a refilling disk is caught before it takes follow-api
/sync down again (2026-11-13..15 outage; disk 100% again
2026-12-14). Cleanup/containment on the box stays Brian-gated."""
import json, re, subprocess, sys, urllib.request
THRESHOLD = 95
MIN_AVAIL_MB = 500
CRITICAL_AVAIL_MB = 50
def parse_pct(df_out):
    m = re.search(r"(\d+)%\s+/\s*$", df_out.strip(), re.M)
    return int(m.group(1)) if m else None
def parse_avail_mb(df_out):
    m = re.search(r"\s([\d.]+)([KMGT]?)\s+\d+%\s+/\s*$", df_out.strip(), re.M)
    if not m: return None
    mult = {"": 1/1048576, "K": 1/1024, "M": 1, "G": 1024, "T": 1024*1024}[m.group(2)]
    return round(float(m.group(1)) * mult)
def classify(pct, avail):
    if pct is None: return "UNREADABLE"
    if avail is not None and avail < CRITICAL_AVAIL_MB: return "CRITICAL"
    if pct >= THRESHOLD or (avail is not None and avail < MIN_AVAIL_MB): return "FULL"
    return "OK"
def escalate(tier, serving):
    # Disk-full while still serving is urgent; disk-full AND not
    # serving is the outage itself -- name it differently so the
    # flip is unmissable in QA output (cycle 2311).
    if tier in ("CRITICAL", "FULL") and not serving:
        return tier + "_DOWN"
    return tier
def format_impact(site_code, api_ok):
    serving = site_code == 200 and api_ok is True
    return f"serving={'yes' if serving else 'no'} site={site_code} follow_api_ok={api_ok}"
def probe_impact():
    site_code = None; api_ok = None
    try:
        with urllib.request.urlopen("https://successbrianvps.com/", timeout=10) as r:
            site_code = r.status; r.read(200)
    except Exception:
        site_code = None
    try:
        with urllib.request.urlopen("https://successbrianvps.com/follow-api/health", timeout=10) as r:
            api_ok = json.loads(r.read().decode("utf-8", "replace")).get("ok") is True
    except Exception:
        api_ok = None
    return site_code == 200 and api_ok is True, format_impact(site_code, api_ok)
def main():
    if "--selftest" in sys.argv:
        assert parse_pct("/dev/sda1 193G 193G 32M 100% /") == 100
        assert parse_pct("/dev/sda1 193G 100G 93G 52% /") == 52
        assert parse_pct("garbage") is None
        assert parse_avail_mb("/dev/sda1 193G 193G 20M 100% /") == 20
        assert parse_avail_mb("/dev/sda1 193G 100G 93G 52% /") == 93*1024
        assert parse_avail_mb("garbage") is None
        assert parse_avail_mb("/dev/sda1 193G 193G 92K 100% /") == 0
        assert parse_avail_mb("/dev/sda1 193G 193G 0 100% /") == 0
        assert classify(100, 0) == "CRITICAL"
        assert classify(100, 20) == "CRITICAL"
        assert classify(96, 400) == "FULL"
        assert classify(52, 93*1024) == "OK"
        assert format_impact(200, True) == "serving=yes site=200 follow_api_ok=True"
        assert format_impact(200, None).startswith("serving=no")
        assert format_impact(None, False).startswith("serving=no")
        assert escalate("CRITICAL", True) == "CRITICAL"
        assert escalate("CRITICAL", False) == "CRITICAL_DOWN"
        assert escalate("FULL", False) == "FULL_DOWN"
        assert escalate("OK", False) == "OK"
        print("VPS_DISK_GUARD_SELFTEST_OK"); return 0
    r = subprocess.run(["ssh","-o","ConnectTimeout=15","-o","BatchMode=yes",
                        "root@100.118.196.66","df -h / | tail -1"],
                       capture_output=True, text=True, timeout=40)
    pct = parse_pct(r.stdout); avail = parse_avail_mb(r.stdout)
    if pct is None:
        print(f"VPS_DISK_UNREADABLE rc={r.returncode} out={r.stdout.strip()[:120]} err={r.stderr.strip()[:120]}")
        return 1
    tier = classify(pct, avail)
    if tier in ("CRITICAL", "FULL"):
        serving, impact = probe_impact()
        print(f"VPS_DISK_{escalate(tier, serving)} pct={pct} avail_mb={avail} threshold={THRESHOLD} min_avail_mb={MIN_AVAIL_MB} critical_avail_mb={CRITICAL_AVAIL_MB} {impact} df={r.stdout.strip()}")
        return 1
    print(f"VPS_DISK_OK pct={pct} avail_mb={avail}")
    return 0
if __name__ == "__main__":
    sys.exit(main())
