#!/bin/bash
# setup.sh: fetches what the tests compare with into work/. Needs no login, installs nothing elsewhere.
set -e -o pipefail; cd "$(dirname "$0")/.."; mkdir -p work/gh work/bin work/py; W=$PWD/work
case $(uname -m) in x86_64) a=amd64 ;; aarch64) a=arm64 ;; *) echo "no gh release for this processor here" >&2; exit 1 ;; esac
gh() { # version, checksum for amd64, checksum for arm64
  [ -x "$W/gh/$1/gh" ] && return; s=$2; [ $a = arm64 ] && s=$3; f=$(mktemp)
  curl -fsSL -o "$f" "https://github.com/cli/cli/releases/download/v$1/gh_$1_linux_$a.tar.gz"
  echo "$s  $f" | sha256sum -c --quiet && mkdir -p "$W/gh/$1" && tar xzf "$f" -C "$W/gh/$1" --strip-components=2 "gh_$1_linux_$a/bin/gh"; rm "$f"; }
gh 2.102.0 bb766f710eef8ede859c18578c72c327597cd4c8a85b06001b1f3843c6019386 7862c86c72f43df3a2d93ddde6f473285b4e2af61b494849846827e513ef6484 & j1=$!
gh 2.103.3 4c806978ffce1cec70853302a56d70ac6da4f19bae7adca4e1a8ab00633dd91d ee32df2323c8847f5fac6cb6b4b69ca75828e9329a8f22f677021f7b3306ce63 & j2=$!
gh 2.108.0 09e70fd99387e52be0194131aafbac111d3404970ccc0a936f77654bba5f691e 46bb1b078dc84ce817b6a14dc1eeb3e1d7c7e6c16f61a84b73ed8a2f4466df02 & j3=$!
{ [ -d work/py/graphql ] || python3 -m pip install -q --target work/py graphql-core==3.3.2; } & j4=$!
{ PATH=$PATH:/usr/local/go/bin; command -v go > /dev/null || [ -x work/go/bin/go ] || curl -fsSL "https://go.dev/dl/go1.25.0.linux-$a.tar.gz" | tar xz -C work; } & j5=$!
{ [ $a = arm64 ] || [ -d work/jammy/usr ] || { mkdir -p work/jammy; curl -fsSL https://cdimage.ubuntu.com/ubuntu-base/releases/22.04/release/ubuntu-base-22.04.5-base-amd64.tar.gz | tar xz -C work/jammy --exclude='dev/*'; }; } & j6=$!
for j in $j1 $j2 $j3 $j4 $j5 $j6; do wait $j; done
# Stand-ins for the original that say a version and leave with 77, so a call that was handed over shows.
for v in 2.102.0 2.103.3 2.108.0 2.95.0; do clang -O1 -static -DVERSION="\"$v\"" test/mark.c -o "work/bin/mark-$v"; done
