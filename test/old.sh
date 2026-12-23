#!/bin/bash
# old.sh OURS MARK ROOT: under alone.sh and with_tls.sh, runs ours inside an unpacked Ubuntu 22.04 (glibc 2.35).
r=$3; mkdir -p $r/t/conf; cp $1 $r/t/gh; cp $2 $r/t/mark; cp /etc/hosts $r/etc/hosts; rm -rf $r/etc/ssl/certs $r/t/.cache; mkdir -p $r/etc/ssl; cp -r /etc/ssl/certs $r/etc/ssl/certs
printf 'version: 1\n' > $r/t/conf/config.yml; printf 'github.com:\n    oauth_token: gho_madeup\n    user: ada\n' > $r/t/conf/hosts.yml
[ -e $r/dev/null ] || : > $r/dev/null; mount --bind /dev/null $r/dev/null
run() { /usr/sbin/chroot $r /usr/bin/env -i HOME=/t GH_CONFIG_DIR=/t/conf BLOOD_GH_ORIGINAL=/t/mark /t/gh "$@"; }
/usr/sbin/chroot $r /usr/bin/ldd --version | head -1; bad=0
is() { local l=$1 want=$2; shift 2; out=$(run "$@" 2>&1); c=$?; if [ $c = $want ]; then echo "$l: ok"; else echo "$l: WRONG, exit $c, $out"; bad=1; fi; }
is "answers over TLS" 0 api fake/pages/1
is "hands over" 77 pr create
l=$(find $r/usr/lib -name 'libssl.so.3' -o -name 'libcrypto.so.3'); for f in $l; do mv $f $f.off; done
is "answers without the system's OpenSSL" 0 api fake/pages/1; for f in $l; do mv $f.off $f; done; exit $bad
