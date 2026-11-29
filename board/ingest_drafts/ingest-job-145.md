# Ingest draft — job 145 (2026-11-16T14:30:29)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=145 captures=[1868, 1873, 1874, 1879] usage={'prompt_tokens': 728, 'completion_tokens': 164, 'total_tokens': 892, 'model': 'penny'}
GAMMA: gamma verdict landed (bus event 942)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 1868
FACTS:
- tools/agent_interface_phase4.sql (new): agent_interface_email_addresses (per-owner secret capability addresses; token SHA-256 hashed only, shown once at creation; domain is a CONFIG PLACEHOLDER, default sbos-owner-domain.example — NOT a real configured domain), agent_interface_email_log (every inbound outcome with reason / capture id / decision), agent_interface_outbox (composed digests at status 'queued' — the CHECK admits 'queued' ONLY, so a 'sent' status is unrepresentable), audit vocabulary widened (email_address_created/revoked, email_accepted/rejected, email_decision, outbox_queued; email-door events carry agent_key 'email-door').
DECISIONS:
- Rule it — and start building v1 (2026-11-15 08:32 CST)
PEOPLE:
- Muse (2026-11-15 09:00 CST)
DATES:
- 2026-11-15 (2026-11-15 08:32 CST ruling)
- 2026-11-15 (2026-11-15 09:00 CST filing)
OPEN_ITEMS:
- LIVE HOOKUP is still pending (2026-11-15)
FLAGS:
- NONE

## CAPTURE 1873
FACTS:
- failing_check_ids=3,7,63,64,68,79,133,136,139,141,142,144,146,181,183,186,189,191,192,195,201,205,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,242,250,252,253,254,255,256,257,258,259,260,261,271,274,278,280,281,282,283,284,285,286,287,288,291,292,293,294,295,296,299,300,301,302,303,304,305,306,307,308,309,310,311,336,338,342,343,344,352,389,397,401,419,421,422,423,424,430,437,439,442,453,454,455,457,458,460,463,466,470,471,472,474,4

## CAPTURE 1874
FACTS:
- SELF-LINK PAGES ARE CLEAR EVIDENCE (weight 0.25) (NONE if none)
- COPYCAT CAUTION (identical_photo_conflicting_names / shared_link_hub_conflicting_names) (NONE if none)
- LOG IT AND BUILD EVIDENCE (evidence_held + evidence_missing) (NONE if none)
DECISIONS:
- SELF-LINK PAGES ARE CLEAR EVIDENCE (weight 0.25) (NONE if none)
- COPYCAT CAUTION (identical_photo_conflicting_names / shared_link_hub_conflicting_names) (NONE if none)
- LOG IT AND BUILD EVIDENCE (evidence_held + evidence_missing) (NONE if none)
PEOPLE:
- NONE — what is now known
DATES:
- 2026-11-15 — what the rulings were made
OPEN_ITEMS:
- NONE — unresolved thing
FLAGS:
- NONE — contradiction / near-duplicate / needs a deeper look

## CAPTURE 1879
FACTS:
- PHASE 5 — WAKE-UP LITE: BUILT + VERIFIED on alpha, successbrian-os commit 6bfa0cd (5 files, additive only: tools/agent_interface.py, tools/agent_interface_phase5.sql, docs/agent-interface/ARRIVAL_PACKET.md + AGENTS.md + skill/SKILL.md)
DECISIONS:
- NONE
PEOPLE:
- Muse — what is now known
DATES:
- 2026-11-15 09:10 CST — filed by Muse
- 2026-11-15 08:32 CST — Brian's ruling
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## Gamma deep pass (REAP verdict, verbatim)

**Verdict for #1874:**

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #1868, #1873, #1874, #1879 — 2026-11-16T14:30:29

**Agent Interface v1 Phase 4 BUILT: email door machinery (capability addresses, auth-gated inbound, outbox-only digests, approve-by-reply) — live hookup pending Brian's go** (capture #1868)
- tools/agent_interface_phase4.sql (new): agent_interface_email_addresses (per-owner secret capability addresses; token SHA-256 hashed only, shown once at creation; domain is a CONFIG PLACEHOLDER, default sbos-owner-domain.example — NOT a real configured domain), agent_interface_email_log (every inbound outcome with reason / capture id / decision), agent_interface_outbox (composed digests at status 'queued' — the CHECK admits 'queued' ONLY, so a 'sent' status is unrepresentable), audit vocabulary widened (email_address_created/revoked, email_accepted/rejected, email_decision, outbox_queued; email-door events carry agent_key 'email-door').
- Rule it — and start building v1 (2026-11-15 08:32 CST)

**[agent-cycle:altair] 130 QA checks failing** (capture #1873)
- failing_check_ids=3,7,63,64,68,79,133,136,139,141,142,144,146,181,183,186,189,191,192,195,201,205,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,242,250,252,253,254,255,256,257,258,259,260,261,271,274,278,280,281,282,283,284,285,286,287,288,291,292,293,294,295,296,299,300,301,302,303,304,305,306,307,308,309,310,311,336,338,342,343,344,352,389,397,401,419,421,422,423,424,430,437,439,442,453,454,455,457,458,460,463,466,470,471,472,474,4

**Identity Resolution: self-link + photo evidence signals built (Brian rulings 2026-11-15)** (capture #1874)
- SELF-LINK PAGES ARE CLEAR EVIDENCE (weight 0.25) (NONE if none)
- COPYCAT CAUTION (identical_photo_conflicting_names / shared_link_hub_conflicting_names) (NONE if none)
- LOG IT AND BUILD EVIDENCE (evidence_held + evidence_missing) (NONE if none)
- SELF-LINK PAGES ARE CLEAR EVIDENCE (weight 0.25) (NONE if none)
- COPYCAT CAUTION (identical_photo_conflicting_names / shared_link_hub_conflicting_names) (NONE if none)
- LOG IT AND BUILD EVIDENCE (evidence_held + evidence_missing) (NONE if none)

**Agent Interface v1 Phase 5 BUILT: wake-up lite (changes feed + signed webhooks + recipes)** (capture #1879)
- PHASE 5 — WAKE-UP LITE: BUILT + VERIFIED on alpha, successbrian-os commit 6bfa0cd (5 files, additive only: tools/agent_interface.py, tools/agent_interface_phase5.sql, docs/agent-interface/ARRIVAL_PACKET.md + AGENTS.md + skill/SKILL.md)

## Proposed record updates (apply only after verification)
- [ ] PEOPLE (from #1868): Muse (2026-11-15 09:00 CST) -> people record
- [ ] DATE (from #1868): 2026-11-15 (2026-11-15 08:32 CST ruling) -> calendar / record
- [ ] DATE (from #1868): 2026-11-15 (2026-11-15 09:00 CST filing) -> calendar / record
- [ ] OPEN (from #1868): LIVE HOOKUP is still pending (2026-11-15) -> follow-up
- [ ] PEOPLE (from #1874): NONE — what is now known -> people record
- [ ] DATE (from #1874): 2026-11-15 — what the rulings were made -> calendar / record
- [ ] OPEN (from #1874): NONE — unresolved thing -> follow-up
- [ ] PEOPLE (from #1879): Muse — what is now known -> people record
- [ ] DATE (from #1879): 2026-11-15 09:10 CST — filed by Muse -> calendar / record
- [ ] DATE (from #1879): 2026-11-15 08:32 CST — Brian's ruling -> calendar / record
