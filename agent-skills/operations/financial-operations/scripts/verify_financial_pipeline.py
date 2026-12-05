#!/usr/bin/env python3
"""Reusable verification for SBOS financial marker + unified report pipeline."""
import subprocess, sys
from pathlib import Path

SCRIPTS = Path("/home/successbrian/scripts/financial")
HERE_NOW = Path("/home/successbrian/here-now/financial")
HOST = "100.118.53.47"

def run(cmd, timeout=180):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout, r.stderr

def check(name, cond):
    print(f"{name}: {'PASS' if cond else 'FAIL'}")
    return cond

checks = []

# 1. Marker ingestion runs
rc, out, _ = run([sys.executable, str(SCRIPTS / "sb_financial_market_markers.py")])
checks.append(check("market_markers_runs", rc == 0 and "Total markers ingested" in out))

# 2. Fear & Greed present
rc, out, _ = run(["bash","-lc", f"unset PGPASSWORD && psql -h {HOST} -U successbrian -d ecosystem_central -tc \"SELECT COUNT(*) FROM public.market_markers WHERE marker_date = CURRENT_DATE AND marker_name = 'fear_greed_index';\""])
checks.append(check("fear_greed_in_db", rc == 0 and out.strip().isdigit() and int(out.strip()) >= 1))

# 3. Dominance present
rc, out, _ = run(["bash","-lc", f"unset PGPASSWORD && psql -h {HOST} -U successbrian -d ecosystem_central -tc \"SELECT COUNT(*) FROM public.market_markers WHERE marker_date = CURRENT_DATE AND marker_name = 'market_cap_dominance';\""])
checks.append(check("dominance_in_db", rc == 0 and out.strip().isdigit() and int(out.strip()) >= 5))

# 4. No junk AED/ARS/VEf macro rows
rc, out, _ = run(["bash","-lc", f"unset PGPASSWORD && psql -h {HOST} -U successbrian -d ecosystem_central -tc \"SELECT COUNT(*) FROM public.market_markers WHERE marker_date = CURRENT_DATE AND marker_type = 'macro' AND marker_name LIKE 'global_market_cap_pct_aed%';\""])
checks.append(check("no_junk_macro", rc == 0 and out.strip() == "0"))

# 5. Unified report contains Key Market Markers
rc, out, _ = run([sys.executable, str(SCRIPTS / "sb_unified_financial_report.py")])
report_text = ""
for p in HERE_NOW.glob("unified-financial-report-*.md"):
    report_text = p.read_text(errors="ignore")
checks.append(check("unified_report_contains_markers", rc == 0 and "Key Market Markers" in report_text and "Fear & Greed" in report_text and "Dominance" in report_text))

# 6. Cron jobs present
rc, out, _ = run(["bash","-lc", "hermes cron list 2>/dev/null | grep -E 'SBOS (Financial Market Markers|Unified Financial Report)' -A2"])
checks.append(check("cron_registered", "SBOS Financial Market Markers" in out and "SBOS Unified Financial Report" in out))

sys.exit(0 if all(checks) else 1)
