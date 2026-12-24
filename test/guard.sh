#!/bin/bash
# guard.sh OURS MARKS: the version check, with stand-ins for the original.
o=$1; m=$2; d=$(mktemp -d); mkdir $d/conf; bad=0; cd "$(dirname "$0")"
printf 'version: 1\nhttp_unix_socket: %s/s\n' $d > $d/conf/config.yml; printf 'github.com:\n    oauth_token: gho_madeup\n    user: ada\n' > $d/conf/hosts.yml
python3 fake_github.py $d/s 2> $d/log & f=$!; until [ -S $d/s ]; do sleep .02; done
export HOME=$d GH_CONFIG_DIR=$d/conf BLOOD_GH_ORIGINAL=$d/gh
is() { rm -f $d/h; HANDED=$d/h $o api fake/pages/1 > $d/out 2>&1; c=$?; if [ -e $d/h ] || [ $c = 77 ]; then g="handed over"; else g="answered"; fi; [ "$g" = "$2" ] || { bad=1; g="$g, WRONG"; }; printf '%-46s %s (exit %s)\n' "$1" "$g" $c; }
cp $m-2.102.0 $d/gh; is "2.102.0, first call" answered; cp $d/.cache/blood-gh/original $d/note1; is "2.102.0, remembered" answered
strace -f -e trace=execve $o api fake/pages/1 2>&1 | grep -c 'execve(' | sed 's/^/   programs started by a remembered call: /'
cp $m-2.103.3 $d/gh; is "updated to 2.103.3 in place" answered; cut -d' ' -f1 --complement $d/.cache/blood-gh/original | tail -1
cp $m-2.95.0 $d/gh; is "2.95.0" "handed over"; is "2.95.0, remembered" "handed over"; rm $d/gh; cp $m-2.102.0 $d/gh2; ln -s gh2 $d/gh; is "a link to 2.102.0" answered; cp $m-2.95.0 $d/gh3; ln -sfn gh3 $d/gh; is "the link moved to 2.95.0" "handed over"; rm $d/gh
printf '#!/bin/sh\nexec %s "$@"\n' $m-2.102.0 > $d/gh; chmod +x $d/gh; is "a script around it" "handed over"
rm $d/gh; cp $m-2.102.0 $d/gh; rm -rf $d/.cache; mkdir $d/.cache; chmod 500 $d/.cache; [ "$(id -u)" = 0 ] && echo "nowhere to remember it: not tried, root may write anywhere" || is "nowhere to remember it" "handed over"; chmod 700 $d/.cache
rm -rf $d/.cache; mkdir -p $d/.cache/blood-gh; head -c 300 /dev/urandom > $d/.cache/blood-gh/original; is "a broken note" answered
printf '#include <string.h>\nint main(int c,char**v){return c==2&&!strcmp(v[1],"--version")?1:77;}\n' > $d/bad.c; clang -static -o $d/bad $d/bad.c; cp $d/bad $d/gh.new; mv $d/gh.new $d/gh; rm -rf $d/.cache; is "no answer about its version" "handed over"; [ -z "$(ls -A $d/.cache/blood-gh)" ] || { bad=1; echo "   WRONG: remembered"; }
rm $d/gh; cp $m-2.102.0 $d/gh; rm -rf $d/.cache; for i in $(seq 30); do (HANDED=$d/h$i $o api fake/pages/1 > $d/o$i 2>&1) & done; wait $(jobs -p | grep -v $f); echo "30 first calls at once: $(sort -u $d/o[0-9]* | wc -l) distinct output, $(ls $d/h[0-9]* 2>/dev/null | wc -l) handed over, $(ls $d/.cache/blood-gh | wc -l) file left"
printf 'github.com:\n    oauth_token: gho_madeup\n    refreshable_oauth_token: x\n    user: ada\n' > $d/conf/hosts.yml; is "a token that expires" "handed over"
kill $f; rm -rf $d; exit $bad
