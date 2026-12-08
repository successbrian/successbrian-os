#!/usr/bin/env python3
"""QA probe for the Asked-For-By-Name proof gate (2026-12-07).

Registered as a daily command check under PM project
asked-for-by-name. Brian's rule (2026-12-07): a pass requires
POSITIVE EVIDENCE the thing works or moves -- not silence, not
presence, not a tool printing its own header. The AFBN fan-evidence
table sat empty for six weeks while check 290 (afbn-status-smoke)
passed on the word SCOREBOARD appearing in the tool's status
output, and the review gauges printed "fans 0" as a neutral
number. This probe carries the outcome assertion the smoke
checks never did:

  evidence   campaignsdesk.afbn_fan_evidence must hold at least
             one recorded fan (the proof gate is 25; zero rows
             since the system's birth 2026-10-28 is a FINDING),
             and campaignsdesk.afbn_stages must have moved
             within 30 days (the stages' own cadence: built
             2026-10-28 with the TNNT dossier recheck due
             2026-11-28, ~monthly).

Prints AFBN_EVIDENCE_OK only when both hold; otherwise prints
the finding and exits 1.
"""

import os
import sys

sys.path.insert(0, os.path.expanduser("~/successbrian-os/tools"))
from sbos_common import pg_one  # noqa: E402

STAGE_MAX_AGE_D = 30


def main():
    fans = pg_one("SELECT count(*) FROM campaignsdesk.afbn_fan_evidence")
    stage_age = pg_one(
        "SELECT extract(day FROM now() - max(updated_at))::int "
        "FROM campaignsdesk.afbn_stages")
    problems = []
    if not fans:
        problems.append(
            "AFBN_EVIDENCE_EMPTY: 0 fan-evidence rows in "
            "campaignsdesk.afbn_fan_evidence (proof gate is 25; "
            "the evidence store has been empty since the system "
            "was built 2026-10-28 -- a gauge at zero is a "
            "finding, not a pass)")
    if stage_age is None or stage_age > STAGE_MAX_AGE_D:
        problems.append(
            f"AFBN_STAGES_STALE: no afbn_stages row has moved in "
            f"{stage_age} days (cadence {STAGE_MAX_AGE_D}d; the "
            f"TNNT dossier recheck fell due 2026-11-28)")
    if problems:
        print(" | ".join(problems))
        return 1
    print(f"AFBN_EVIDENCE_OK fans={fans} stage_age_d={stage_age}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
