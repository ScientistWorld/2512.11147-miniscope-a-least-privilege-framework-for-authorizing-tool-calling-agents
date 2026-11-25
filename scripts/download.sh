#!/bin/bash
# Download the public artifacts this environment is built from.
#
# Run on a node with internet access BEFORE building the container or
# submitting compute jobs. Idempotent: files that already exist are skipped.
#
# Estimated total download size: ~1 MB
# Estimated disk usage after extraction: ~1 MB
#
# What is fetched:
#   Google API discovery documents for the four Google applications the paper
#   evaluates (Gmail, Google Calendar, Google Drive, Google Cloud Storage).
#   Each discovery document lists every API method together with the OAuth
#   scopes that authorize it -- the "mapping from each API method to its
#   accepted permission scopes" the paper takes as input (Sec. 4.1).
#
# The processed scope/method specifications used by the gym are committed in
# data/specs/ (and frozen copies in eval/test/specs/). They were built from the
# discovery documents fetched on 2026-11-25 with
#   python data/build_specs.py data/downloads/discovery data/specs
# Google revises these documents over time, so a fresh download may differ
# slightly from the committed specs; the committed specs are the benchmark.

set -e

cd /home/user

DEST=data/downloads/discovery
mkdir -p "$DEST"

fetch() {
  local name="$1" url="$2"
  if [ -s "$DEST/$name" ]; then
    echo "skip $DEST/$name (exists)"
  else
    echo "fetch $url -> $DEST/$name"
    curl -fsSL --retry 3 -o "$DEST/$name.part" "$url"
    mv "$DEST/$name.part" "$DEST/$name"
  fi
}

fetch gmail_v1.json    "https://gmail.googleapis.com/\$discovery/rest?version=v1"
fetch calendar_v3.json "https://www.googleapis.com/discovery/v1/apis/calendar/v3/rest"
fetch drive_v3.json    "https://www.googleapis.com/discovery/v1/apis/drive/v3/rest"
fetch storage_v1.json  "https://www.googleapis.com/discovery/v1/apis/storage/v1/rest"

echo "Discovery documents are in $DEST"
