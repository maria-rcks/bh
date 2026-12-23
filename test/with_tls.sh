#!/bin/bash
# with_tls.sh COMMAND...: runs it while api.github.com is the made-up GitHub, over real TLS. Under alone.sh.
set -u; here=$(cd "$(dirname "$0")" && pwd); d=$(mktemp -d); store=/etc/ssl/certs/ca-certificates.crt; [ "$ALONE" ] || { echo "run it under alone.sh" >&2; exit 2; }
q() { openssl "$@" 2>/dev/null; }
# CA names a folder that keeps the authority from one run to the next, for programs that have it built in.
if [ -n "${CA:-}" ] && [ -e "$CA/ca.pem" ]; then cp "$CA"/ca.{key,pem} $d/; else
q req -x509 -newkey rsa:2048 -nodes -keyout $d/ca.key -out $d/ca.pem -days ${CA_DAYS:-9} -subj "/CN=Test CA" -addext basicConstraints=critical,CA:TRUE -addext keyUsage=critical,keyCertSign
[ -z "${CA:-}" ] || { mkdir -p "$CA"; cp $d/ca.{key,pem} "$CA/"; }; fi
q req -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -keyout $d/k -out $d/csr -subj "/CN=api.github.com"
printf 'subjectAltName=DNS:api.github.com\nkeyUsage=critical,digitalSignature\nextendedKeyUsage=serverAuth\nbasicConstraints=critical,CA:FALSE\n' > $d/ext
q x509 -req -in $d/csr -CA $d/ca.pem -CAkey $d/ca.key -CAcreateserial -out $d/c -extfile $d/ext -days 9; cat $d/c $d/k > $d/both
echo "127.0.0.1 api.github.com" >> /etc/hosts; cat $d/ca.pem >> $store; cp $d/ca.pem /etc/ssl/certs/$(openssl x509 -hash -noout -in $d/ca.pem).0
s=(); for i in $(seq ${SERVERS:-8}); do python3 ${SERVER:-$here/fake_github.py} --tls $d/both 2>> $d/log & s+=($!); done
until (exec 3<> /dev/tcp/127.0.0.1/443) 2> /dev/null; do sleep .05; done; [ "${SERVERS:-8}" = 1 ] || sleep .7
"$@"; r=$?
kill "${s[@]}"; rm -rf $d; exit $r
