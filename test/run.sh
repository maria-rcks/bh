#!/bin/bash
# run.sh OURS ORIGINAL [first seed] [cases per seed] [group]: eight comparisons side by side.
cd "$(dirname "$0")"; [ -x "$1" ] || { echo "no $1" >&2; exit 1; }; o=$(mktemp -d); f=${3:-1}
for s in $(seq $f $((f + 7))); do JOBS=3 timeout ${LIMIT:-300} python3 compare.py "$1" "$2" $s ${4:-150} $5 > $o/$s 2>&1 & done; wait
grep -h -A9 '^DIFF\|^Traceback' $o/* | cut -c1-${WIDTH:-330} | head -${LINES_MAX:-60}
awk '/ here, /{h[$1" "$2]+=$(NF-4); d[$1" "$2]+=$(NF-2)} END{for(k in h) printf "%-13s %5d here, %4d handed over\n", k, h[k], d[k]}' $o/* | sort
# A run that was cut off or crashed has no last line, and that is a failure too.
cat $o/* | grep ' equal, ' | awk '{e+=$1; n+=$3; b+=$5} END{print e" of "n" equal, "b" different"; if (NR<8) print 8-NR" runs did not finish"; exit b>0 || NR<8}'; r=$?; rm -r $o; exit $r
