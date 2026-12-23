#!/bin/bash
# jq.sh ["seeds"] [cases per seed]: builds our jq and the one inside gh, and compares them.
# NEW=new compares with gojq 0.12.20 instead of 0.12.19.
set -e -o pipefail; cd "$(dirname "$0")"; W=$(cd .. && pwd)/work; . ./env.sh; d=$W/jq$NEW; seeds=${1:-1 2 3 4 5 6}; rm -rf "$d"; mkdir -p "$d"
cp -r ../src ../package.lock "$d/"; cp jq_cases.blood "$d/src/"; sed 's/entry: "bh.main"/entry: "bh.jqcases.main"/' ../package.blood > "$d/package.blood"
(cd "$d" && blood pkg fetch > /dev/null && blood build -o ours | tail -3)
o=$W/bin/jq-in-gh$NEW
if [ ! -x "$o" ]; then
  cp -r jq_oracle "$d/o"; [ -z "$NEW" ] || sed -i 's/go-gh\/v2 v2.16.1/go-gh\/v2 v2.17.1/; s/gojq v0.12.19/gojq v0.12.20/' "$d/o/go.mod"
  (cd "$d/o" && go mod tidy 2> /dev/null && go build -o "$o" .)
fi
p=(); for s in $seeds; do timeout 300 python3 jq_diff.py "$d/ours" "$o" $s ${2:-25000} $NEW > "$d/$s.txt" 2>&1 & p+=($!); done
r=0; for x in "${p[@]}"; do wait $x || r=1; done
grep -h -A3 '^DIFF\|^LATE\|^Trace' "$d"/*.txt | cut -c1-320 | head -${LINES_MAX:-40} || true
awk '/left to the original, /{s+=$1; b+=$3; l+=$5; g+=$9; n+=$NF} END{print s" equal, "b" different, "l" left to gh, "g" given up on the way, of "n}' "$d"/*.txt; exit $r
