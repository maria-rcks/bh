#!/bin/bash
# nomut.sh OURS: documents and calls that change something, or might, never reach the network from us.
o=$1; d=$(mktemp -d); mkdir $d/conf; cd "$(dirname "$0")"; n=0; sent=0
printf 'version: 1\nhttp_unix_socket: %s/s\n' $d > $d/conf/config.yml; printf 'github.com:\n    oauth_token: gho_madeup\n    user: ada\n' > $d/conf/hosts.yml
python3 -c "
import socket,sys
s=socket.socket(socket.AF_UNIX); s.bind('$d/s'); s.listen(50)
while 1: c,_=s.accept(); open('$d/hits','a').write('x'); c.close()" & f=$!; until [ -S $d/s ]; do sleep .02; done
while IFS= read -r q; do n=$((n+1)); for k in -f -F; do env HOME=$d GH_CONFIG_DIR=$d/conf BLOOD_GH_ORIGINAL=$MARK $o api graphql $k "query=$(printf "$q")" > /dev/null 2>&1; [ $? = 77 ] || { echo "not handed over: $q"; sent=1; }; done; done <<'Q'
mutation{a}
mutation M{a}
  # note\n mutation{a}
query{a} mutation{b}
{a} mutation{b}
fragment F on T{a} mutation{b}
query A{a}\rmutation B{b}
# x\rmutation{b}\n{a}
subscription{a}
query Q{a} subscription S{b}
\xef\xbb\xbfmutation{a}
{a} }mutation{b}
"mutation" {a}
type Mutation{a:Int}
extend schema{query:Q}
query mutation
fragment F on T{a}
{a(b:"""x\\""" ) } mutation{b}
{a(b:"\\u{61}")} 
{a(b:"\n")}
Q
# Whatever says how to ask, in every spelling. Read as a GET, a DELETE would seem to work and change nothing.
w=0; no() { w=$((w+1)); env HOME=$d GH_CONFIG_DIR=$d/conf BLOOD_GH_ORIGINAL=$MARK $o "$@" > /dev/null 2>&1; [ $? = 77 ] || { echo "not handed over: $*"; sent=1; }; }
for m in POST PUT PATCH DELETE HEAD OPTIONS QUERY post Delete "GET " " GET" GETS "" G; do
  no api -X "$m" repos/o/r; no api repos/o/r -X "$m"; no api "-X$m" repos/o/r; no api repos/o/r --method "$m"; no api "--method=$m" repos/o/r; no api -X GET repos/o/r -X "$m"; no api -iX "$m" repos/o/r; no api repos/o/r -X "$m" -f a=b; no api repos/o/r -X "$m" --paginate; no api repos/o/r --jq . -X "$m"
done
for x in "-f a=b" "-F a=1" "--raw-field a=b" "--field a=1" "--input -" "--input $0" "-X GET --input -" "-H X-HTTP-Method-Override:DELETE" "-H X-Method:POST" "-X GET -H X-HTTP-Method:PUT" "--hostname x.test" "--preview x"; do no api repos/o/r $x; no api $x repos/o/r; done
no api graphql -X GET -f 'query={a}'; no api graphql -X POST -f 'query={a}'; no api /graphql -f 'query=mutation{a}'
for x in "pr create -t a -b b" "pr comment 1 -b a" "pr merge 1" "pr close 1" "pr reopen 1" "pr edit 1 --title a" "pr review 1 -a" "pr ready 1" "pr checkout 1" "issue create -t a -b b" "issue close 1" "issue comment 1 -b a" "issue edit 1 --title a" "issue delete 1" "run cancel 1" "run rerun 1" "run delete 1" "release create v1" "release delete v1" "release edit v1" "release upload v1 $0" "repo delete o/r" "secret set A -b b" "workflow run a.yml" "auth logout" "pr view 1 --web" "issue view 1 -w" "release view v1 --web"; do no $x -R o/r; done
echo "$w calls, $n documents, twice each: $(cat $d/hits 2>/dev/null | wc -c) reached the network"; [ -s $d/hits ] && sent=1; kill $f; rm -rf $d; exit $sent
