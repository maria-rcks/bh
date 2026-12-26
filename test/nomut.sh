#!/bin/bash
# nomut.sh OURS: incomplete or unsupported writes must fail before any request.
set -eu
o=$(realpath "$1"); d=$(mktemp -d); mkdir "$d/conf"
printf 'version: 1\nhttp_unix_socket: %s/s\n' "$d" > "$d/conf/config.yml"
python3 -c '
import socket,sys
s=socket.socket(socket.AF_UNIX); s.bind(sys.argv[1]+"/s"); s.listen(50)
while True:
    c,_=s.accept()
    with open(sys.argv[1]+"/hits","a") as f: f.write("x")
    c.close()' "$d" & f=$!
trap 'kill "$f" 2>/dev/null || true; wait "$f" || true; rm -rf "$d"' EXIT
until [ -S "$d/s" ]; do kill -0 "$f"; sleep .02; done
export HOME="$d" GH_CONFIG_DIR="$d/conf" GH_TOKEN=gho_madeup GH_REPO=o/r BLOOD_GH_ORIGINAL=/bin/true
n=0
while read -r -a args; do
  n=$((n+1))
  code=0
  PATH=/nonexistent "$o" "${args[@]}" >"$d/out" 2>"$d/err" || code=$?
  if [ "$code" != 1 ] || [ -s "$d/out" ] || [ ! -s "$d/err" ] || [ -s "$d/hits" ]; then
    echo "expected a local refusal: ${args[*]}" >&2
    cat "$d/err" >&2
    exit 1
  fi
done <<'CASES'
api repos/o/r -X GETS
api repos/o/r -X DELETE --paginate
api graphql -X GET -f query={a}
api repos/o/r -X PUT --unsupported
api repos/o/r -X POST --hostname x.test
pr create -b body
pr comment 7
pr merge 7
pr merge 7 --merge --squash
pr review 7
pr checkout 7
issue edit 1
issue comment 1
issue close https://github.com/o/r/issues/7 -R other/repo
label delete urgent
run delete 1
release delete v1
release delete-asset v1 file
repo delete o/r
repo create name
auth logout
auth status --show-token
CASES
echo "$n local refusals without a request"
