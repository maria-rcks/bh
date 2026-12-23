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
# More than a pipe holds, or it's chance whether the reader has left by the time of the last write.
one $o $g "reader leaves early" "for i in 1 2 3; do \$g api fake/large/2 | head -c 1 > /dev/null; echo \${PIPESTATUS[0]}; done"
one $o $g "reader never reads" "\$g api fake/large/2 | true; echo \${PIPESTATUS[0]}"
one $o $g "closed input" "\$g ${c[*]} <&- | md5sum; echo \$?"
one $o $g "C locale" "LC_ALL=C \$g pr view 7 -R o/r --json title,body,comments | md5sum"
one $o $g "UTF-8 locale" "LC_ALL=C.UTF-8 \$g pr view 7 -R o/r --json title,body,comments | md5sum"
one $o $g "no such folder" "cd $d && mkdir gone && cd gone && rmdir ../gone && \$g ${e[*]}; echo \$?"
one $o $g "version" "\$g --version; \$g version; echo \$?"
one $o $g "version, broken settings" "mkdir -p $d/bad; echo 'a: [' > $d/bad/config.yml; GH_CONFIG_DIR=$d/bad \$g --version; echo \$?"
one $o $g "version, no settings" "GH_CONFIG_DIR=$d/none \$g --version; echo \$?"
i=0; while read -r w; do i=$((i+1)); one $o $g "full disk: $w" "\$g $w -R o1/r-1 > /dev/full; echo \$?"; done <<'Q'
pr list
pr list --state all
pr list --state closed -L 90
pr list --json number
issue list
issue list --json number
issue view 9 --comments
pr checks 7
pr checks 7 --json name
pr diff 7
pr diff 7 --name-only
pr view 7 --json title
release list
release list --json name
release view
release view --json name
run list --json status
Q
one $o $g "search, full disk" "\$g search prs x > /dev/full; echo \$?"
one $o $g "leaves early, no signal" "trap '' PIPE; for i in 1 2; do \$g ${c[*]} | head -c 1 > /dev/null; echo \${PIPESTATUS[0]}; done"
one $o $g "version, full disk" "\$g --version > /dev/full; echo \$?"
one $o $g "version, settings a file" "echo x > $d/file; GH_CONFIG_DIR=$d/file \$g --version > $d/v 2>&1; echo \$?; head -c 60 $d/v"
for n in 1 4 5 8; do one $o $g "reply without its last $n" "\$g api fake/cut/$n > $d/v; echo \$?"; done
for n in 0 1 2 3 8 9 40 41 100 101; do one $o $g "reply, more after its end, $n" "\$g api fake/more/$n | md5sum; echo \${PIPESTATUS[0]}"; done
# gh gives up when a value has another type, and takes the last of two in any letters. Half a list would look whole.
while IFS='|' read -r w k; do for x in $k; do one $o $g "odd reply: $w, $x" "\$g $w -R o/odd-$x | md5sum; echo \${PIPESTATUS[0]}"; done; done <<'Q'
issue list -L 150|hasNextPage-text hasNextPage-number hasNextPage-list hasNextPage-object endCursor-number title-twice title-upper number-text labels-list
pr list -L 150 --json number,isDraft,createdAt|hasNextPage-text hasNextPage-list isDraft-number createdAt-text createdAt-yes number-twice number-upper
pr checks 7|hasNextPage-text name-number conclusion-list
run list --json name|total_count-yes head_commit-list id-text run_attempt-text event-object name-twice name-upper
run view 10000000007 --json name|jobs_url-number head_repository-text head_branch-yes
release list|hasNextPage-text isDraft-text publishedAt-text
search issues x|total_count-text incomplete_results-number created_at-text labels-text site_admin-text title-twice title-upper
Q
for n in 150 300 9999 10001; do one $o $g "error, $n deep" "\$g api fake/deep/$n --jq .a | md5sum; echo \$?"; done
kill $f; rm -rf $d; exit $bad
