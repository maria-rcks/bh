#!/bin/bash
# guard.sh OURS MARKS: existing, missing and incompatible executables must all be ignored.
set -eu
o=$(realpath "$1"); m=$(realpath -m "$2"); d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
export HOME="$d" GH_CONFIG_DIR="$d/conf" HANDED="$d/handed"
unset GH_TOKEN GITHUB_TOKEN TARGET
for v in 2.102.0 2.103.3 2.108.0 2.95.0 missing; do
  export BLOOD_GH_ORIGINAL="$m-$v"
  [ "$v" = missing ] || test -x "$BLOOD_GH_ORIGINAL"
  version=$(PATH=/nonexistent "$o" --version)
  [[ $version = "gh version 2.108.0 (bh)"* ]]
  test "$(PATH=/nonexistent "$o" config get git_protocol)" = https
  test "$(PATH=/nonexistent "$o" config get spinner)" = enabled
  PATH=/nonexistent "$o" config get editor > "$d/out"
  test ! -s "$d/out"
  PATH=/nonexistent "$o" config list > "$d/out"
  test "$(wc -l < "$d/out")" = 16
  grep -qx 'api_host=' "$d/out"
  grep -qx 'git_protocol=https' "$d/out"
  grep -qx 'prefer_editor_prompt=disabled' "$d/out"
  code=0
  PATH=/nonexistent "$o" not-a-command bogus > "$d/out" 2>"$d/err" || code=$?
  test "$code" = 1 && test ! -s "$d/out" || exit 1
  grep -q 'unsupported' "$d/err"
  test ! -e "$HANDED"
  test ! -e "$d/.cache/blood-gh/original"
  test ! -e "$d/.cache/blood-gh/words"
done
printf 'no fallback or version probes across five configurations\n'
