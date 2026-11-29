# RE Findings — <artifact name>

- **Artifact:** <exact name / identifier / version or revision>
- **Class:** binary | firmware | file-format | protocol | api |
  web-page-or-funnel | device | listing | model-file | other
- **Question:** <the exact question this teardown must answer,
  in the owner's words>
- **Date / investigator:** <YYYY-MM-DD / agent or person>
- **Registry key:** re.<artifact-slug> (ecosystem_intel,
  category reverse-engineering)

## Evidence inventory

Raw evidence first, verbatim where it matters. Every item names
its source.

| # | Evidence | Source |
|---|----------|--------|
| 1 |          |        |

## Structure map

Components, what each takes in, what it puts out, what state it
keeps. Edges labeled observed / source-stated / inferred.

- <component> — in: <> · out: <> · state: <>

Data path traced end to end: <the one unit followed through>

## Claims

| Claim | How known | Evidence |
|-------|-----------|----------|
|       | measured / source-stated / inferred / unknown | |

## Unknown list

Explicit. Each unknown is a work item, not an embarrassment.

- <unknown — and what would resolve it>

## Verdict

The answer to the question above, in plain words, with the
claim that carries the decision named and how it was verified
a second way (if a decision rides on it).

## Filing checklist

- [ ] Registry fact written: `re.<artifact-slug>` in
      ecosystem_intel, category `reverse-engineering`
- [ ] Intel Bridge capture filed with the full findings
- [ ] Atlas queue task `task:re-<artifact-slug>` updated to
      its outcome
- [ ] If verified and durable: second-brain pointer entry
      added by the owning writer (artifact, where the map
      lives, verdict, expiry)
