# Delta Reporting and AnythingLLM Push

Use this reference for recurring KiloCode model-health cron runs.

## Reliable comparison source

1. Run `/home/agents/workspace/scripts/model-health-check.py`.
2. Read the current `/home/agents/workspace/config/model-health.json`.
3. Find the latest prior `model-health-*.json` document in the `sbos-tools-services` AnythingLLM workspace. Do not assume `/home/agents/workspace/config/model-health-previous.json` is current; it can be stale or fail to rotate.
4. Parse the prior report's per-model status table and compare by exact model ID.

## State comparison

- Good prior states: `OK`, `RATE_LIMITED`.
- Bad current states: `BAD_RESPONSE`, `EXCEPTION`, `ERROR`, `TIMEOUT`, `UNAVAILABLE`.
- Count `degraded`, `improved`, and `unchanged` separately.
- A missing/null `message.content` that produces `EXCEPTION` is a checker/parser failure until the raw response proves otherwise.
- A hard-coded probe ID returning HTTP 404 may simply be obsolete. Keep catalog presence separate from live response health.

## Push and verify

Build a timestamped document such as `model-health-YYYYMMDD-HHMM.json`, insert its row into `workspace_documents` for `sbos-tools-services`, copy the JSON into `storage/documents/custom-documents/`, and verify both the database row and the file. The report is a log artifact even when it says the fleet is unhealthy; Brian receives only a new worsening delta.

## Delivery rule

If no model newly transitions from a good state to a bad state, no new fallback is triggered, and no provider newly goes down, the cron deliverable is exactly:

`[SILENT]`

## Verified Sep 11 workflow

1. Copy the current `/home/agents/workspace/config/model-health.json` to a timestamped temporary baseline immediately before running the checker. This is valid only when the copy is made immediately before the run and its timestamp/provenance is checked; otherwise use the latest prior `model-health-*.json` document in the `sbos-tools-services` AnythingLLM workspace.
2. Run `/home/agents/workspace/scripts/model-health-check.py` and read the fresh JSON.
3. Compare exact model IDs and status strings. Treat `OK` → any non-`OK` as a degradation, non-`OK` → non-`OK` as unchanged, and non-`OK` → `OK` as an improvement. Also treat a newly absent tier recommendation or newly selected fallback as a delta.
4. Treat an `EXCEPTION` caused by null/missing `message.content` as a checker/parser failure until the raw HTTP response is inspected; do not infer a provider outage from that exception alone.
5. Build a timestamp-derived document ID, insert the report into `sbos-tools-services`, copy the JSON to `storage/documents/custom-documents/`, and verify both the `workspace_documents` row and the file before deciding whether to notify Brian.
