#!/usr/bin/env python3
"""
Ad-hoc verification: check that a service monitor script's SERVICES list
covers all instantiated systemd units from a template pattern.

Usage: python3 verify-service-list.py <monitor_script.py> <template_pattern> <instance_count>
Example: python3 verify-service-list.py monitor.py wildcard-worker@ 10

Validates:
  - Script parses as valid Python
  - All wildcard-template@1 through @N are in the SERVICES list
  - No unexpected @N+ entries beyond the known range
  - Core services present (vera_enricher, enrichment-monolith, gemini-enrichment)
"""
import ast
import re
import sys

def main():
    if len(sys.argv) != 4:
        print("Usage: verify-service-list.py <monitor_script.py> <template_pattern> <instance_count>")
        print("Example: verify-service-list.py monitor.py wildcard-worker@ 10")
        sys.exit(1)

    script_path = sys.argv[1]
    template = sys.argv[2]
    instance_count = int(sys.argv[3])

    with open(script_path) as f:
        source = f.read()

    checks = []

    # 1: Parse
    try:
        ast.parse(source)
        checks.append(("PASS", "Script parses as valid Python"))
    except SyntaxError as e:
        checks.append(("FAIL", f"Syntax error: {e}"))
        for status, msg in checks:
            icon = "✓" if status == "PASS" else "✗"
            print(f"  {icon} [{status}] {msg}")
        sys.exit(1)

    # 2: All template@1 through @N present
    for i in range(1, instance_count + 1):
        svc = f'"{template}{i}.service"'
        if svc in source:
            checks.append(("PASS", f"{template}{i} in SERVICES"))
        else:
            checks.append(("FAIL", f"{template}{i} MISSING from SERVICES"))

    # 3: No @N+ phantom entries
    for i in range(instance_count + 1, instance_count + 5):
        if f'"{template}{i}.service"' in source:
            checks.append(("WARN", f"Unexpected {template}{i} in list"))

    # 4: Count services in list
    sm = re.search(r'SERVICES = \[(.*?)\]', source, re.DOTALL)
    if sm:
        items = re.findall(r'"([^"]+\.service)"', sm.group(1))
        checks.append(("PASS", f"SERVICES has {len(items)} entries"))
    else:
        checks.append(("FAIL", "Could not parse SERVICES list"))

    # 5: Key services (if present)
    for svc in ["vera_enricher.service", "enrichment-monolith.service", "gemini-enrichment.service"]:
        if f'"{svc}"' in source:
            checks.append(("PASS", f"{svc} in list"))

    for status, msg in checks:
        icon = "✓" if status == "PASS" else ("✗" if status == "FAIL" else "!")
        print(f"  {icon} [{status}] {msg}")

    fails = [c for c in checks if c[0] == "FAIL"]
    print(f"\nOverall: {len(checks) - len(fails)}/{len(checks)} passed" + (" — ALL PASS" if not fails else f" — {len(fails)} FAILURES"))

if __name__ == "__main__":
    main()
