#!/bin/bash
# doc.sh [documents per seed]: builds our GraphQL reader as a program and compares it with graphql-core.
set -e -o pipefail; cd "$(dirname "$0")"; W=$(cd .. && pwd)/work; . ./env.sh; d=$W/doc; rm -rf "$d"; mkdir -p "$d"
cp -r ../src ../package.lock "$d/"; cp doc_cases.blood "$d/src/"; sed 's/entry: "bh.main"/entry: "bh.doccases.main"/' ../package.blood > "$d/package.blood"
(cd "$d" && blood pkg fetch > /dev/null && blood build -o ours | tail -1); p=()
for s in 1 2 3 4 5 6 7 8; do timeout 300 python3 doc_diff.py "$d/ours" $((RANDOM * 8 + s)) ${1:-12000} > "$d/$s.txt" 2>&1 & p+=($!); done
r=0; for x in "${p[@]}"; do wait $x || r=1; done
grep -h '^WRONG\|Error' "$d"/*.txt | head -12 || true
awk '/queries taken/{t+=$1; n+=$4; m+=$7; w+=$11} END{print t" queries taken, "n" refused rightly, "m" valid ones left to gh, "w" wrongly taken"}' "$d"/[1-8].txt; exit $r
