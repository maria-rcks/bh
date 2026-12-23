#!/bin/bash
# nomut.sh OURS: documents that change something, or might, never reach the network from us.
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
echo "$n documents, twice each: $(cat $d/hits 2>/dev/null | wc -c) reached the network"; [ -s $d/hits ] && sent=1; kill $f; rm -rf $d; exit $sent
