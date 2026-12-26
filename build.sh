#!/bin/bash
# build.sh linux OUT          one static file for this machine
# build.sh mac-ir DIR         on Linux: emits the code for Apple silicon
# build.sh mac-link DIR OUT   on a Mac: compiles and links it with clang
set -euo pipefail; cd "$(dirname "$0")"
# A fresh machine has none of the packages the lock names.
case ${1-} in linux | mac-ir) blood pkg fetch > /dev/null ;; esac
case ${1-} in
linux)
  # The C library and the TLS library are built from pinned sources, once, into work/.
  a=$(uname -m); c=${MUSL_DIR:-work/musl}; t=${TLS_DIR:-work/tls}
  (static/musl.sh "$c" && MUSL_INCLUDE=$(realpath "$c/include") tls/build.sh "$t") & tls=$!
  w=$(mktemp -d); trap 'rm -rf "$w"' EXIT; mkdir "$w/o"
  # From a copy without Blood's cache: what an earlier build left there changes how the code is cut up.
  cp -r src package.blood package.lock "$w/"; (cd "$w" && blood build bh.main --emit ir -o "$w/ir" > /dev/null)
  # Blood's crash reporter costs seven system calls at every start. Without it a crash ends the program with
  # its signal, as in any C program. Its block cache reads the environment and maps 2 MB before the first
  # allocation; the edit leaves the state that BLOOD_RT_NOCACHE=1 would.
  sed -i '/^@llvm.global_ctors = /d' "$w"/ir/*.ll
  # std/rt/mem.blood puts CACHE_SAN_INIT and CACHE_NOCACHE_ON in bits 31 and 29 of word 0.
  # Only 0.0.22 starts with the 512-byte marker in bit 32. Recheck the flags on upgrades.
  version=$(blood --version | cut -d' ' -f2)
  tls_head='@__blood_rt_tls = hidden thread_local(initialexec) global'
  case "$version $(grep -h '^@__blood_rt_tls = ' "$w"/ir/*-rt.ll)" in
    "0.0.22 $tls_head { i64, [63 x i64] } { i64 4294967296, [63 x i64] zeroinitializer }, align 16") initial=4294967296 ;;
    "0.0.23 $tls_head [512 x i8] zeroinitializer, align 16") initial=0 ;;
    *) echo "the runtime's thread state has moved; look at this script" >&2; exit 1 ;;
  esac
  tls_flags=$((initial | (1 << 31) | (1 << 29)))
  sed -i "/^@__blood_rt_tls = /c\\$tls_head { i64, [63 x i64] } { i64 $tls_flags, [63 x i64] zeroinitializer }, align 16" "$w"/ir/*-rt.ll
  # What happens without memory is in static/last.c.
  grep -q '^define hidden void @__blood_trap_arena_out_of_memory(' "$w"/ir/*-rt.ll || { echo "the runtime's way to run out of memory has moved; look at this script" >&2; exit 1; }
  sed -i 's/^define hidden void @__blood_trap_arena_out_of_memory(/define weak hidden void @__blood_trap_arena_out_of_memory(/' "$w"/ir/*-rt.ll
  flags=$(sed -n 's/^cflags: //p' "$w/ir/MANIFEST.txt")
  ls "$w"/ir/*.ll | xargs -P "$(nproc)" -I{} sh -c 'clang -w -c '"$flags"' -flto=full "$1" -o "$2/$(basename "$1").o"' _ {} "$w/o"
  [ "$a" != x86_64 ] || for f in mem alloc; do clang -O2 -march=x86-64-v3 -fPIC -fno-builtin -c static/$f.c -o "$w/o/$f.o"; done
  wait $tls
  for f in checkout bus last; do clang -O2 -fPIC -nostdlibinc -isystem "$c/include" -c static/$f.c -o "$w/o/$f.o"; done
  m=$c/lib
  # The addresses change at every start and the tables are read-only after it, as in a dynamic program.
  clang -O2 $(grep -o -- '-march=[^ ]*' <<< "$flags") -flto=full -fuse-ld=lld -static-pie -nostdlib -Wl,--gc-sections -Wl,-O2 -Wl,-s -Wl,--build-id=none -Wl,-z,relro -Wl,-z,now -Wl,--pack-dyn-relocs=relr \
    "$m/rcrt1.o" "$m/crti.o" "$w"/o/*.o "$t/tls.a" "$m/libc.a" "$(clang --print-libgcc-file-name)" "$m/crtn.o" -o "$2"
  ! readelf -d "$2" | grep -q NEEDED ;;
mac-ir) blood build bh.main --target macos-arm64 --emit ir -o "$2" ;;
mac-link)
  t=${TLS_DIR:-work/tls}; tls/build.sh "$t"; t=$(cd "$t" && pwd); for f in checkout bus; do clang -O2 -c static/$f.c -o "$t/$f.o"; done
  sed "s#^\(\"\$CC\" .* -lm\)\$#\1 '$t/tls.a' '$t/checkout.o' '$t/bus.o'#" "$2/bootstrap.sh" > "$2/link.sh"; grep -q tls.a "$2/link.sh"
  CC=clang sh "$2/link.sh" && mv "$2/blood0" "$3" ;;
*) sed -n 2,4p "$0"; exit 2 ;;
esac
