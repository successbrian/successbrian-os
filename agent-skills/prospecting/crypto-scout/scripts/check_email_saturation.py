#!/usr/bin/env python3
"""
Crypto Scout — Email Saturation Check
Run BEFORE starting a clone cycle. Checks if clone-based cycle will yield 0 net-new leads.

If >80% of candidate emails already exist in people.emails (any source),
skip cloning and switch to API-first approach:
  gh api search/repositories?q=<query>&per_page=10
  gh api repos/<owner>/<repo>/commits?per_page=5
Then extract author names/emails directly from API response.

See references/sep19-2026-api-first-cycle.md for full details.

Usage: python3 check_email_saturation.py <candidate_emails_file>
"""
import sys
import subprocess

DB = "psql -h /var/run/postgresql -U successbrian -d people_unified"

def check_saturation(candidates):
    """Check what % of candidates already have emails in DB."""
    emails = "','".join(candidates)
    query = f"SELECT COUNT(*) FROM people.emails WHERE lower(email) IN ('{emails.lower()}');"
    result = subprocess.run([DB, "-t", "-A", "-c", query], capture_output=True, text=True)
    existing = int(result.stdout.strip() or 0)
    return existing, len(candidates)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 check_email_saturation.py <emails_file>")
        print("  emails_file: one email per line")
        sys.exit(1)

    with open(sys.argv[1]) as f:
        candidates = [line.strip() for line in f if line.strip() and '@' in line]

    existing, total = check_saturation(candidates)
    pct = (existing / total * 100) if total > 0 else 0

    print(f"Candidates: {total}  |  Already in DB: {existing}  |  Saturation: {pct:.1f}%")
    if pct >= 80:
        print("WARNING: HIGH SATURATION - Switch to API-first approach")
        print("  See references/sep19-2026-api-first-cycle.md")
    elif pct >= 50:
        print("WARNING: MODERATE SATURATION - API-first recommended")
    else:
        print("OK: LOW SATURATION - clone cycle may yield net-new leads")
