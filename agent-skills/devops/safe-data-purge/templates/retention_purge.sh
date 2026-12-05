#!/bin/bash
# Retention purge: move files older than DAYS to a trash dir, hard-delete trash older than TRASH_DAYS.
# Silent when nothing to purge (cron-friendly). Use --dry-run to preview.
# Override with env: DOCS_DIR, TRASH_DIR, PATTERN (default '*.json'), DAYS, TRASH_DAYS.
set -uo pipefail

DOCS_DIR="${DOCS_DIR:-/path/to/target/dir}"
TRASH_DIR="${TRASH_DIR:-$DOCS_DIR/../_trash}"
PATTERN="${PATTERN:-*.json}"
DAYS="${DAYS:-30}"
TRASH_DAYS="${TRASH_DAYS:-14}"
DRY=0
[ "${1:-}" = "--dry-run" ] && DRY=1

COUNT=$(find "$DOCS_DIR" -maxdepth 1 -name "$PATTERN" -mtime +$DAYS 2>/dev/null | wc -l)

if [ "$COUNT" -eq 0 ]; then
  # still self-clean trash silently
  find "$TRASH_DIR" -maxdepth 1 -type f -mtime +$TRASH_DAYS -delete 2>/dev/null
  exit 0
fi

SIZE_BYTES=$(find "$DOCS_DIR" -maxdepth 1 -name "$PATTERN" -mtime +$DAYS -printf '%s\n' 2>/dev/null | awk '{s+=$1} END {print s+0}')
SIZE_MB=$((SIZE_BYTES / 1048576))

if [ "$DRY" -eq 1 ]; then
  echo "DRY-RUN: $COUNT files (${SIZE_MB} MB) older than ${DAYS} days would be moved to trash."
  exit 0
fi

mkdir -p "$TRASH_DIR"
# move + reset mtime: without the touch, the self-clean below immediately hard-deletes
# these files because they keep their OLD mtime (already > TRASH_DAYS). touch makes the
# recoverable window actually start at move time.
find "$DOCS_DIR" -maxdepth 1 -name "$PATTERN" -mtime +$DAYS \
  -exec sh -c 'f="$1"; mv "$f" "$2/"; touch "$2/$(basename "$f")"' _ {} "$TRASH_DIR" \;

# -print -delete (not -delete | wc -l): -delete alone does not print, so wc -l would read 0.
TRASHED=$(find "$TRASH_DIR" -maxdepth 1 -type f -mtime +$TRASH_DAYS -print -delete 2>/dev/null | wc -l)
echo "Purged $COUNT files (${SIZE_MB} MB) older than ${DAYS} days -> $TRASH_DIR (hard-deleted ${TRASHED} trash files older than ${TRASH_DAYS}d)."
