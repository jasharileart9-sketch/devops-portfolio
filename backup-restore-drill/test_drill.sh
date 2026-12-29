#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
test_dir=$(mktemp -d)
trap 'rm -rf -- "$test_dir"' EXIT
mkdir "$test_dir/work"
cp -R sample "$test_dir/before"
export TMPDIR="$test_dir/work"
bash drill.sh > "$test_dir/normal"
grep -Fq 'PASS: restored files match' "$test_dir/normal"
echo "PASS: normal round trip"
result=0
bash drill.sh --simulate-damage > "$test_dir/fault" 2>&1 || result=$?
[[ "$result" == 1 ]]
grep -Fq 'Nothing was extracted' "$test_dir/fault"
echo "PASS: modified archive rejected"
diff -qr sample "$test_dir/before"
echo "PASS: source unchanged"
[[ -z $(ls -A "$TMPDIR") ]]
echo "PASS: temporary directory cleaned"
