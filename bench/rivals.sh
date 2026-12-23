#!/bin/bash
# rivals.sh: fetches the other clients that bench.py measures, into work/rivals. Where the authors offer a
# finished program it is that one, else it is built the way their readme says. Needs cargo, and for gcli a C
# compiler, bison, flex and libcurl's headers.
set -e -o pipefail; cd "$(dirname "$0")/.."; mkdir -p work/rivals; R=$PWD/work/rivals; export PATH=$HOME/.cargo/bin:$PATH
[ "$(uname -m)" = x86_64 ] || { echo "the finished programs here are for x86_64" >&2; exit 1; }
get() { # name, address, path inside
  [ -x "$R/$1" ] && return; d=$(mktemp -d); curl -fsSL "$2" -o "$d/a"; case $2 in *.zst) tar --zstd -xf "$d/a" -C "$d" ;; *.gz | *.tgz) tar xzf "$d/a" -C "$d" ;; *) cp "$d/a" "$d/$1" ;; esac
  install -m 755 "$(find "$d" -type f -path "*$3" | head -1)" "$R/$1"; rm -r "$d"; }
G=https://github.com; j=()
get hub $G/mislav/hub/releases/download/v2.14.2/hub-linux-amd64-2.14.2.tgz bin/hub & j+=($!)
get octo $G/octo-cli/octo-cli/releases/download/v0.23.0/octo-cli_0.23.0_Linux_x86_64.tar.gz octo & j+=($!)
get restish $G/rest-sh/restish/releases/download/v2.3.0/restish-2.3.0-linux-amd64.tar.gz restish & j+=($!)
get github-mcp-server $G/github/github-mcp-server/releases/download/v2.4.2/github-mcp-server_Linux_x86_64.tar.gz github-mcp-server & j+=($!)
get cha $G/mintktkr/cha/releases/download/v0.2.0/cha-0.2.0-1-x86_64.pkg.tar.zst bin/cha & j+=($!)
get gitar $G/jordilin/gitar/releases/download/v1.1.14/gr-x86_64-unknown-linux-gnu.tar.gz gr & j+=($!)
get xh $G/ducaale/xh/releases/download/v0.26.3/xh-v0.26.3-x86_64-unknown-linux-musl.tar.gz /xh & j+=($!)
get jaq $G/01mf02/jaq/releases/download/v3.2.0/jaq-x86_64-unknown-linux-gnu jaq & j+=($!)
{ [ -x "$R/gh-rs" ] || { cargo install -q --git $G/AkashPriyadarshii/gh-rs --rev e76ed8b8b965a2d546a53d9980ab7fb4a7f39e34 --locked --root "$R/cargo" && cp "$R/cargo/bin/gh-rs" "$R/"; }; } & j+=($!)
{ [ -x "$R/gcli" ] || { rm -rf "$R/gcli-src"; git -c advice.detachedHead=false clone -q --depth 1 -b v2.14.1 $G/herrhotzenplotz/gcli "$R/gcli-src" && cd "$R/gcli-src" && ./configure --release > "$R/gcli.log" 2>&1 && make -j4 >> "$R/gcli.log" 2>&1 && cp "$(find . -name gcli -type f -perm -u+x | head -1)" "$R/gcli" && strip "$R/gcli"; }; } & j+=($!)
r=0; for x in "${j[@]}"; do wait $x || r=1; done; ls -l "$R" | awk 'NR>1 && $1 !~ /^d/ {print $5, $9}'; exit $r
