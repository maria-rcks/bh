#!/bin/bash
# all.sh: builds bh and compares it with three versions of gh, on made-up data. Needs no login and no root.
cd "$(dirname "$0")"; W=$(cd .. && pwd)/work; ./setup.sh || exit 1; . ./env.sh; 
(cd .. && ./build.sh linux "$W/bin/bh") || exit 1
o=$W/bin/bh; m=$W/bin/mark-$NEWEST; g=$W/gh/$NEWEST/gh
# Groups run side by side, one for every four processors, and print in order at the end.
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT; lanes=$(($(nproc) / 4)); i=100
group() { while [ "$(jobs -rp | wc -l)" -ge $((lanes > 0 ? lanes : 1)) ]; do sleep .1; done; i=$((i + 1)); { n=$1 b=$SECONDS; shift; "$@" > "$t/out$i" 2>&1 || echo "$n" > "$t/bad$i"; { echo "== $n, $((SECONDS - b)) s"; cat "$t/out$i"; } > "$t/$i"; } & }
group "standalone execution" ./guard.sh $o "$W/bin/mark"
group "issue list @me" python3 issue_me.py $o $g
group "pr list filters" python3 pr_list.py $o $g
group "pr checks results" python3 pr_checks.py $o $g
for v in $VERSIONS; do MARK=$W/bin/mark-$v group "same output as gh $v" ./run.sh $o "$W/gh/$v/gh" $RANDOM ${N:-90}; done
MARK=$m group "GraphQL" ./run.sh $o $g $RANDOM 60 graph
group "GraphQL reader" ./doc.sh
for v in $VERSIONS; do group "settings, $v" python3 conf.py $o "$W/gh/$v/gh" "$W/bin/mark-$v"; done
for v in $VERSIONS; do group "the checkout's repository, $v" ./alone.sh python3 checkout.py $o "$W/gh/$v/gh" "$W/bin/mark-$v" $RANDOM 200; done
for v in $VERSIONS; do group "a token in the keyring, $v" python3 keyring.py $o "$W/gh/$v/gh" "$W/bin/mark-$v" $RANDOM; done
for v in $VERSIONS; do group "hostile logs, $v" python3 zips.py $o "$W/gh/$v/gh" "$W/bin/mark-$v" clang $RANDOM; done
group "kept logs" python3 logs.py $o $g $m $RANDOM
for x in "" run release plain plain; do MARK=$m NO_GH=1 JOBS=8 group "without any other gh${x:+, $x}" ./alone.sh python3 compare.py $o $g $RANDOM 200 $x; done
for k in 1 2; do NO_GH=1 group "pr status without any other gh, $k" ./alone.sh python3 checkout.py $o $g $m $RANDOM 200; done
MARK=$m group "invalid writes stay local" ./nomut.sh $o
for v in $VERSIONS; do group "addresses in replies, $v" python3 urls.py $o "$W/gh/$v/gh" "$W/bin/mark-$v" $RANDOM 1500; done
group "jq, gojq 0.12.19" ./jq.sh "$RANDOM $RANDOM $RANDOM $RANDOM $RANDOM" 20000
NEW=new group "jq, gojq 0.12.20" ./jq.sh "$RANDOM $RANDOM $RANDOM $RANDOM $RANDOM" 20000
MARK=$m group "broken input" python3 fuzz.py $o 25 $RANDOM
group "output" ./output.sh $o $g
group "certificates and connections" ./alone.sh python3 tls.py $o $g $m
TLS=1 MARK=$m group "same output over TLS" ./alone.sh ./with_tls.sh ./run.sh $o $g $RANDOM 50
[ ! -d "$W/jammy" ] || group "inside Ubuntu 22.04" ./alone.sh ./with_tls.sh ./old.sh $o $m "$W/jammy"
wait; cat "$t"/[0-9]*; if cat "$t"/bad* 2> /dev/null > "$t/failed"; then sed 's/^/FAILED: /' "$t/failed"; exit 1; else echo "ALL PASSED"; fi
