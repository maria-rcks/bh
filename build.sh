#!/bin/bash
# build.sh linux OUT          builds for this machine
# build.sh mac-ir DIR         on Linux: emits the code for Apple silicon
# build.sh mac-link DIR OUT   on a Mac: compiles and links it with clang
set -e; cd "$(dirname "$0")"
# A fresh machine has none of the packages the lock names.
case $1 in linux | mac-ir) blood pkg fetch > /dev/null ;; esac
case $1 in
linux)
  # Blood packs relocations in a way that needs glibc 2.36, so the file wouldn't even start on Ubuntu 22.04,
  # and a program that doesn't start can't hand over. The manifest takes no such flag; the linking compiler does.
  cc=$(mktemp); trap 'rm -f "$cc"' EXIT; real=$(command -v "${BLOOD_CC:-clang}")
  printf '#!/bin/sh\ncase " $* " in *" -c "*|*" -E "*|*" --version "*|*" -v "*) exec %s "$@" ;; esac\nexec %s "$@" -Wl,-z,nopack-relative-relocs\n' "$real" "$real" > "$cc"; chmod +x "$cc"
  BLOOD_CC=$cc blood build bh.main -o "$2"
  ! readelf -V "$2" | grep -q GLIBC_ABI_DT_RELR ;;
mac-ir) blood build bh.main --target macos-arm64 --emit ir -o "$2" ;;
mac-link) CC=clang sh "$2/bootstrap.sh" && mv "$2/blood0" "$3" ;;
*) sed -n 2,4p "$0"; exit 2 ;;
esac
