#!/usr/bin/env python3
"""
cslb_contractors name-match filter — the PRIMARY ACTIVE VEIN (small-biz owners).

Extracts fresh, deployable Grade-A/B candidates from people_unified.people.people
(source='cslb_contractors') using the strict reduced-local-part EQUALITY gate.

Proven working in cycles #616-#623. Re-runnable each heartbeat before drawing 8-10.

USAGE:
    python3 cslb_contractors_filter.py [--top 40] [--leads /path/to/leads-found.md]

OUTPUT:
    "Strength A (first+last / last+first): N" + "Strength B (initial+last / first+last-initial): N"
    followed by the top-N owner-preferred candidates sorted by role rank then strength,
    each line:  "First Last | BUSINESS | LICENSE | ROLE | City, ST | email"

PIPELINE (matches the working recipe):
    1. Extract deployed emails from leads-found.md (grep -oP email regex).
    2. Dump cslb_contractors rows via psql to /tmp/cslb_raw.tsv.
    3. Filter: personal ISP/webmail domain + reduced-local-part EQUALITY gate
       + not-already-deployed + real-CA city (wrong-state exclusion) + owner-level role.
    4. Sort by owner-role rank (Sole Owner > CEO/President > General Partner >
       LLC/Member > Partner > Officer > generic Owner), then strength A before B.
"""

import argparse
import re
import subprocess
import sys

LEADS_PATH = "/home/successbrian/gotbackup-agent-output/leads-found.md"

# Personal ISP/webmail domains — the PRIMARY quality gate. Business catch-alls
# (info@, frontdesk@, hello@) and branded domains are NOT individuals -> skip.
PERSONAL_DOMAINS = {
    "gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "live.com", "aol.com",
    "icloud.com", "protonmail.com", "pm.me", "msn.com", "comcast.net", "att.net",
    "sbcglobal.net", "bellsouth.net", "verizon.net", "netzero.com", "juno.com",
    "earthlink.net", "cox.net", "charter.net", "frontier.com", "frontiernet.net",
    "centurylink.net", "embarqmail.com", "windstream.net", "suddenlink.net",
    "optimum.net", "optonline.net", "roadrunner.com", "q.com", "swbell.net",
    "pacbell.net",
}

# Wrong-state city contamination — rows where city is NOT a real CA municipality
# (Reno CA, Yakima CA, Sandy CA, McLean CA, etc.). Expand as new junk is found.
BAD_CITIES = {
    "reno", "yakima", "sandy", "mclean", "cave junction", "eagle", "las vegas",
    "alpharetta", "asheville", "bozeman", "raleigh", "memphis", "saint louis",
    "st louis", "minneapolis", "buckeye",  # Buckeye is AZ, not CA (seen on cslb rows #624)
    # NEW — discovered Cycle #627 (CSLB principals whose city was overwritten by
    # out-of-state enrichment cross-refs: TX Notary, Orlando STR, NOLA STR).
    "denver",        # CO
    "bullhead city", # AZ
    "austin",        # TX
    "houston",       # TX
    "albuquerque",   # NM
    "thrall",        # TX
    "kansas city",   # MO
    "whitesboro",    # TX
    "minden",        # NV
}

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def norm(s: str) -> str:
    """Strip every non-a-z char and lowercase — the 'reduced' form used for matching."""
    return re.sub(r"[^a-z]", "", s.lower())


def reduced_local(email: str) -> str:
    return norm(email.split("@", 1)[0])


def domain_of(email: str) -> str:
    return email.split("@", 1)[1].lower()


def role_rank(role: str) -> int:
    """Lower = better owner-level role. RME (employee) is excluded upstream."""
    r = role.lower()
    if "sole owner" in r:
        return 0
    if "chief executive officer" in r or "president" in r:
        return 1
    if "general partner" in r:
        return 2
    if "llc member" in r or "managing member" in r or "member" in r:
        return 3
    if "partner" in r:
        return 4
    if "officer" in r:
        return 5
    if "owner" in r:
        return 6
    return 9


def load_deployed_emails(path: str) -> set:
    out = set()
    try:
        with open(path) as f:
            for email in EMAIL_RE.findall(f.read()):
                out.add(email.lower())
    except FileNotFoundError:
        print(f"WARN: leads file not found at {path} — dedup will be empty", file=sys.stderr)
    return out


def dump_raw() -> str:
    """Dump cslb_contractors to a TSV. Returns the tsv path."""
    tsv = "/tmp/cslb_raw.tsv"
    q = (
        "SELECT id, first_name, last_name, city, state, primary_email, "
        "extra_data->>'notes' FROM people.people "
        "WHERE source='cslb_contractors' AND primary_email ~ '@' AND primary_email != ''"
    )
    cmd = ["psql", "-d", "people_unified", "-t", "-A", "-F", "\t", "-c", q]
    with open(tsv, "w") as f:
        subprocess.run(cmd, stdout=f, check=False)
    return tsv


def filter_candidates(tsv: str, deployed: set):
    strength_a, strength_b = [], []
    with open(tsv) as f:
        for line in f:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 7:
                continue
            pid, first, last, city, state, email, notes = parts[:7]
            if not first or not last or not email:
                continue
            e = email.strip().lower()
            if not EMAIL_RE.fullmatch(e):
                continue
            if domain_of(e) not in PERSONAL_DOMAINS:
                continue
            if e in deployed:
                continue
            if city.strip().lower() in BAD_CITIES:
                continue
            role = ""
            m = re.search(r"Role:\s*(.*?)(?:\s*\|\s*Email|$)", notes)
            if m:
                role = m.group(1).strip()
            # Wrong-state cross-reference contamination (#633): out-of-state
            # enrichment cross-refs (NOLA STR, Orlando STR) overwrite the city
            # OR bleed into the role field. Reject any row carrying a crossref
            # marker anywhere in city/role/notes.
            blob = (city + " " + role + " " + notes).lower()
            if "crossref" in blob or "nola str" in blob or "orlando str" in blob:
                continue
            if "responsible managing employee" in role.lower():
                continue  # RME is an employee, not an owner
            fn, ln = norm(first), norm(last)
            if not fn or not ln:
                continue
            red = reduced_local(e)
            fl, lf = fn + ln, ln + fn
            fi_l, f_li = fn[0] + ln, fn + ln[0]
            row = (pid, first, last, city, state, email, role, notes)
            if red == fl or red == lf:
                strength_a.append(row + ("A",))
            elif red == fi_l or red == f_li:
                strength_b.append(row + ("B",))
    return strength_a, strength_b


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=40)
    ap.add_argument("--leads", default=LEADS_PATH)
    args = ap.parse_args()

    deployed = load_deployed_emails(args.leads)
    tsv = dump_raw()
    strength_a, strength_b = filter_candidates(tsv, deployed)

    print(f"Strength A (first+last / last+first): {len(strength_a)}")
    print(f"Strength B (initial+last / first+last-initial): {len(strength_b)}")

    def sortkey(x):
        pid, first, last, city, state, email, role, notes, s = x
        return (role_rank(role), s)

    strength_a.sort(key=sortkey)
    strength_b.sort(key=sortkey)

    print(f"\n=== TOP {args.top} STRENGTH-A (owner-preferred) ===")
    for x in strength_a[: args.top]:
        pid, first, last, city, state, email, role, notes, s = x
        bus = ""
        m = re.search(r"Business:\s*(.*?)(?:\s*\|\s*License|$)", notes)
        if m:
            bus = m.group(1).strip()
        lic = ""
        m = re.search(r"License:\s*(\d+)", notes)
        if m:
            lic = m.group(1)
        print(f"{first} {last} | {bus} | {lic} | {role} | {city}, {state} | {email}")


if __name__ == "__main__":
    main()
