#!/bin/bash
# run.sh [options of bench.py]: every row, in a network of its own. Needs test/setup.sh and a build in work/bin/bh.
cd "$(dirname "$0")/.."; W=$PWD/work; [ -x work/bin/bh ] || { ./test/setup.sh && ./build.sh linux work/bin/bh || exit 1; }
command -v jq curl tc > /dev/null || { echo "needs jq, curl and tc" >&2; exit 1; }
[ work/bin/measure -nt bench/measure.c ] || clang -O2 -static bench/measure.c -o work/bin/measure || exit 1
export COMMIT=${COMMIT:-$(git rev-parse --short HEAD 2> /dev/null)}; . test/env.sh
case " $* " in *" --rivals "*) [ -x work/rivals/hub ] || bench/rivals.sh || exit 1; export ASKED=$W/asked CA=$W/ca CA_DAYS=3650 ;; esac
SERVERS=1 SERVER=$PWD/bench/server.py exec test/alone.sh test/with_tls.sh python3 bench/bench.py "$@"
