#!/usr/bin/env bash
# Restore only the archive produced by this invocation, in an isolated directory.
set -euo pipefail
cd -- "$(dirname -- "$0")"
if [[ $# -gt 1 || ( $# -eq 1 && "$1" != "--simulate-damage" ) ]]; then
  echo "Usage: bash drill.sh [--simulate-damage]" >&2
  exit 2
fi
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
mkdir "$work/restore"
tar -czf "$work/backup.tar.gz" -C sample .
echo "1. Created a temporary snapshot of sample/."
(
  cd "$work"
  sha256sum backup.tar.gz > backup.sha256
  if [[ "${1:-}" == "--simulate-damage" ]]; then
    printf 'training fault' >> backup.tar.gz
  fi
  if ! sha256sum --check --status backup.sha256; then
    echo "STOP: snapshot changed. Nothing was extracted." >&2
    exit 1
  fi
  echo "2. Checksum verified."
  tar -xzf backup.tar.gz -C restore
)
diff -qr sample "$work/restore"
echo "3. PASS: restored files match the originals."
