#!/bin/bash
# output.sh OURS ORIGINAL: a full disk, closed streams, a reader that leaves early and two locales.
cd "$(dirname "$0")"; d=$(mktemp -d); mkdir $d/conf; bad=0
printf 'version: 1\nhttp_unix_socket: %s/s\n' $d > $d/conf/config.yml; printf 'github.com:\n    oauth_token: gho_madeup\n    user: ada\n' > $d/conf/hosts.yml
python3 fake_github.py $d/s 2> /dev/null & f=$!; until [ -S $d/s ]; do sleep .02; done
export HOME=$d GH_CONFIG_DIR=$d/conf BLOOD_GH_ORIGINAL=$(realpath $2)
c=(api fake/pages/250?per_page=100); e=(api fake/status/404?3)
one() { # label, script with $g
  a=$(g=$1 bash -c "$4" 2>&1); b=$(g=$2 bash -c "$4" 2>&1); if [ "$a" = "$b" ]; then r=same; else r=DIFFERENT; bad=1; fi
  printf '%-26s %s\n' "$3" "$r"; [ $r = same ] || printf '   ours %s\n   gh   %s\n' "$a" "$b"; }
o=$(realpath $1); g=$(realpath $2)
one $o $g "full disk" "\$g ${c[*]} > /dev/full; echo \$?"
one $o $g "full disk, error reply" "\$g ${e[*]} > /dev/full; echo \$?"
one $o $g "closed output" "\$g ${c[*]} >&-; echo \$?"
one $o $g "closed error stream" "\$g ${e[*]} 2>&-; echo \$?"
one $o $g "reader leaves early" "for i in 1 2 3; do \$g ${c[*]} | head -c 1 > /dev/null; echo \${PIPESTATUS[0]}; done"
one $o $g "reader never reads" "\$g ${c[*]} | true; echo \${PIPESTATUS[0]}"
one $o $g "closed input" "\$g ${c[*]} <&- | md5sum; echo \$?"
one $o $g "C locale" "LC_ALL=C \$g pr view 7 -R o/r --json title,body,comments | md5sum"
one $o $g "UTF-8 locale" "LC_ALL=C.UTF-8 \$g pr view 7 -R o/r --json title,body,comments | md5sum"
one $o $g "no such folder" "cd $d && mkdir gone && cd gone && rmdir ../gone && \$g ${e[*]}; echo \$?"
one $o $g "version" "\$g --version; \$g version; echo \$?"
one $o $g "version, broken settings" "mkdir -p $d/bad; echo 'a: [' > $d/bad/config.yml; GH_CONFIG_DIR=$d/bad \$g --version; echo \$?"
one $o $g "version, no settings" "GH_CONFIG_DIR=$d/none \$g --version; echo \$?"
one $o $g "version, full disk" "\$g --version > /dev/full; echo \$?"
one $o $g "version, settings a file" "echo x > $d/file; GH_CONFIG_DIR=$d/file \$g --version > $d/v 2>&1; echo \$?; head -c 60 $d/v"
for n in 1 4 5 8; do one $o $g "reply without its last $n" "\$g api fake/cut/$n > $d/v; echo \$?"; done
for n in 150 300 9999 10001; do one $o $g "error, $n deep" "\$g api fake/deep/$n --jq .a | md5sum; echo \$?"; done
kill $f; rm -rf $d; exit $bad
