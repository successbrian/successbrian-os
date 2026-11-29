#!/usr/bin/env python3
"""Ingest freshness — measures the ECOSYSTEM's ingestion lag.

# @docmap successbrian_os.ingest_leg

Doctrine (Brian, 2026-11-14): "everything dumps. the ecosystem
manages the rest from there." This check therefore measures the
ecosystem, never the producers: lag = dump -> processed for
Intel Bridge captures taken by the standing ingestion leg
(successbrian_os.capture_ingest, past the leg's epoch).

FAILS LOUDLY (exit 1, INGEST_FRESH_FAIL) when:
  * the oldest unprocessed capture past the epoch is more than
    24 hours old, or
  * captures were dumped in the last 24h, none were processed
    in the last 24h, and the oldest unprocessed is already
    more than 2 hours old (a dead pipeline, caught early), or
  * the leg's epoch was never initialized.
Otherwise prints INGEST_FRESH_OK with the lag as a number, so
lag is a visible measurement instead of something Brian has
to discover by asking why nothing was ingested.

Registered as a daily PM QA check on project sbos-ingest-leg.
"""
import sys

sys.path.insert(0, "/home/successbrian/successbrian-os/tools")
import sbos_common  # noqa: E402


def main():
    epoch = sbos_common.pg_one(
        "SELECT value FROM successbrian_os.capture_ingest_state "
        "WHERE key = 'epoch_capture_id'")
    if epoch is None:
        print("INGEST_FRESH_FAIL: ingestion leg epoch never "
              "initialized (ingest_producer has not run)")
        return 1
    epoch = int(epoch)
    row = sbos_common.pg_rows(
        "SELECT COUNT(*), "
        "COALESCE(EXTRACT(EPOCH FROM (now() - MIN(c.created_at)))"
        " / 3600.0, 0) FROM atlas.scattered_captures c "
        "LEFT JOIN successbrian_os.capture_ingest m "
        "  ON m.capture_id = c.id "
        "WHERE c.id > %s AND m.processed_at IS NULL",
        (epoch,))
    unprocessed, oldest_age_h = int(row[0][0]), float(row[0][1])
    dumped_24h = sbos_common.pg_one(
        "SELECT COUNT(*) FROM atlas.scattered_captures "
        "WHERE id > %s AND created_at > now() - interval "
        "'24 hours'", (epoch,)) or 0
    processed_24h = sbos_common.pg_one(
        "SELECT COUNT(*) FROM successbrian_os.capture_ingest "
        "WHERE processed_at > now() - interval '24 hours'") or 0
    if unprocessed and oldest_age_h > 24:
        print(f"INGEST_FRESH_FAIL: {unprocessed} unprocessed "
              f"capture(s) past epoch {epoch}; oldest is "
              f"{oldest_age_h:.1f}h old (limit 24h)")
        return 1
    if dumped_24h and not processed_24h and oldest_age_h > 2:
        print(f"INGEST_FRESH_FAIL: {dumped_24h} capture(s) "
              f"dumped in the last 24h, zero processed in the "
              f"last 24h, oldest unprocessed already "
              f"{oldest_age_h:.1f}h old — pipeline looks dead")
        return 1
    print(f"INGEST_FRESH_OK: epoch={epoch} "
          f"unprocessed={unprocessed} "
          f"oldest_unprocessed_age_h={oldest_age_h:.1f} "
          f"dumped_24h={dumped_24h} processed_24h={processed_24h}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
